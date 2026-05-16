import asyncio
import json
import re
from urllib.parse import urljoin

from ..core.finding import Finding, Severity
from ..core.module import Module


GRAPHQL_PATHS = ["/graphql", "/api/graphql", "/v1/graphql", "/query", "/api"]

INTROSPECTION_QUERY = """
{
  __schema {
    queryType { name }
    mutationType { name }
    types {
      name
      kind
      fields { name args { name type { name kind ofType { name kind } } } }
    }
  }
}
""".strip()


SQL_ERROR_RE = re.compile(
    r"(sql syntax|sqlite_|sqlstate\[|psql:|pg_query|ORA-\d{5}|odbc.*sql|microsoft.*odbc.*sql|"
    r"mysqli?_|unclosed quotation|quoted string not properly terminated)",
    re.I,
)


class GraphQLModule(Module):
    name = "graphql"
    description = "Detect GraphQL endpoints, run introspection, and probe each top-level query field for SQL errors."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        endpoint = await self._find_endpoint(target)
        if not endpoint:
            return findings

        # Finding 1: introspection enabled (info-level on its own; bad in production)
        schema = await self._introspect(endpoint)
        if schema is None:
            findings.append(Finding(
                module=self.name,
                title="GraphQL endpoint discovered (introspection disabled)",
                severity=Severity.INFO,
                target=endpoint,
                description="A GraphQL endpoint was found but introspection appears disabled.",
                evidence=f"Endpoint: {endpoint}",
                remediation="Continue to keep introspection disabled in production. Restrict the endpoint by auth.",
                cwe="",
            ))
            return findings

        query_type = (schema.get("queryType") or {}).get("name")
        type_map = {t["name"]: t for t in schema.get("types", []) if t.get("name")}
        query_fields = []
        if query_type and query_type in type_map:
            query_fields = type_map[query_type].get("fields") or []

        findings.append(Finding(
            module=self.name,
            title="GraphQL introspection enabled",
            severity=Severity.MEDIUM,
            target=endpoint,
            description="Introspection is enabled, exposing the full schema to anyone. Attackers can map every type, query, and mutation.",
            evidence=f"queryType={query_type}; query fields={len(query_fields)}",
            remediation="Disable introspection in production. Most GraphQL servers expose a flag (e.g., Apollo `introspection: false`).",
            cwe="CWE-200",
            references=["https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/12-API_Testing/01-Testing_GraphQL"],
        ))

        # Probe each top-level query field with a single-quote-laden String argument
        sem = asyncio.Semaphore(4)

        async def probe(field):
            args = field.get("args") or []
            string_args = [a["name"] for a in args if _is_string(a.get("type"))]
            if not string_args:
                return None
            arg_str = ", ".join(f'{a}: "wrx\'sql"' for a in string_args)
            query = f'{{ {field["name"]}({arg_str}) }}'
            async with sem:
                try:
                    r = await self.client.post(
                        endpoint, json={"query": query}, timeout=12,
                        headers={"content-type": "application/json"},
                    )
                except Exception:
                    return None
            text = r.text or ""
            if SQL_ERROR_RE.search(text):
                return (field["name"], string_args, text[:400])
            return None

        results = await asyncio.gather(*(probe(f) for f in query_fields))
        for hit in [r for r in results if r]:
            field_name, args, snippet = hit
            findings.append(Finding(
                module=self.name,
                title=f"GraphQL field '{field_name}' triggers SQL error",
                severity=Severity.HIGH,
                target=endpoint,
                description="A GraphQL query field appears to concatenate input into a SQL query.",
                evidence=f"Field: {field_name}\nArgs probed: {args}\nResponse snippet: {snippet}",
                remediation="Use parameterized queries / ORMs. Validate and reject untrusted strings in GraphQL resolvers.",
                cwe="CWE-89",
            ))

        return findings

    async def _find_endpoint(self, target: str) -> str:
        for path in GRAPHQL_PATHS:
            url = urljoin(target.rstrip("/") + "/", path.lstrip("/"))
            try:
                # POST a minimal query — GraphQL endpoints respond with 200/400, not 404
                r = await self.client.post(url, json={"query": "{__typename}"},
                                           headers={"content-type": "application/json"}, timeout=8)
            except Exception:
                continue
            if r.status_code in (200, 400) and ("__typename" in r.text or "errors" in r.text.lower() or "data" in r.text.lower()):
                try:
                    body = r.json()
                except Exception:
                    continue
                if isinstance(body, dict) and ("data" in body or "errors" in body):
                    return url
        return ""

    async def _introspect(self, endpoint: str):
        try:
            r = await self.client.post(endpoint, json={"query": INTROSPECTION_QUERY},
                                       headers={"content-type": "application/json"}, timeout=15)
        except Exception:
            return None
        try:
            body = r.json()
        except Exception:
            return None
        return ((body or {}).get("data") or {}).get("__schema")


def _is_string(t):
    if not isinstance(t, dict):
        return False
    if t.get("name") == "String":
        return True
    inner = t.get("ofType")
    return _is_string(inner) if isinstance(inner, dict) else False

from .headers import SecurityHeadersModule
from .cookies import CookieFlagsModule
from .tls import TLSModule
from .recon import ReconModule
from .cors import CORSModule
from .dirbust import DirBustModule
from .openredirect import OpenRedirectModule
from .xss import XSSReflectModule
from .sqli import SQLiBasicModule
from .portscan import PortScanModule
from .graphql import GraphQLModule

ALL_MODULES = [
    ReconModule,
    SecurityHeadersModule,
    CookieFlagsModule,
    TLSModule,
    CORSModule,
    DirBustModule,
    OpenRedirectModule,
    XSSReflectModule,
    SQLiBasicModule,
    GraphQLModule,
    PortScanModule,
]

MODULES_BY_NAME = {m.name: m for m in ALL_MODULES}

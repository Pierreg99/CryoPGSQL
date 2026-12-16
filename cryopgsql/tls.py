"""Explicit local TLS configuration using operator-supplied certificate/key files."""
import ssl

def server_context(certfile,keyfile):
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version=ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certfile,keyfile)
    return context

from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.server import SimpleXMLRPCRequestHandler

from config import RPC_HOST, RPC_PORT
from common.db import get_recent_messages, get_online_users


class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)


def add(x, y):
    return x + y


def rpc_get_recent_messages(limit=50):
    return get_recent_messages(limit=limit)


def rpc_get_online_users():
    return get_online_users()


def main():
    with SimpleXMLRPCServer(
        (RPC_HOST, RPC_PORT),
        requestHandler=RequestHandler,
        allow_none=True,
        logRequests=True,
    ) as server:
        server.register_introspection_functions()

        server.register_function(add, "add")
        server.register_function(rpc_get_recent_messages, "get_recent_messages")
        server.register_function(rpc_get_online_users, "get_online_users")

        print(f"[RPC] Serving on {RPC_HOST}:{RPC_PORT}")
        server.serve_forever()


if __name__ == "__main__":
    main()

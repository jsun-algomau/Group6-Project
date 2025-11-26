import xmlrpc.client
from config import RPC_HOST, RPC_PORT


def main():
    proxy = xmlrpc.client.ServerProxy(f"http://{RPC_HOST}:{RPC_PORT}/RPC2")
    print("2 + 3 =", proxy.add(2, 3))
    print("Online users:", proxy.get_online_users())
    print("Recent messages:", proxy.get_recent_messages(10))


if __name__ == "__main__":
    main()

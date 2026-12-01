from server.repository.db_repository.sqlite_server_message_repository      import SqLiteServerMessageRepository
from server.network.tcp_server                                             import TcpServer
from server.services.chat_manager                                          import ChatManager
import asyncio


async def main() -> None:
    db = SqLiteServerMessageRepository('server.db')
    server = TcpServer()
    manager = ChatManager(server, db)
    server.add_observer(manager)
    await server.start()
    await asyncio.Event().wait()


asyncio.run(main())
import asyncio
import struct
import socket

async def recv_all(reader: asyncio.StreamReader, n: int) -> bytes:
    data = b''
    while len(data) < n:
        more = await reader.read(n - len(data))
        if not more:
            raise ConnectionError("Socket closed prematurely")
        data += more
    return data

async def handle_socks_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    try:
        # 1. SOCKS5 handshake
        ver = await reader.read(1)
        if ver != b'\x05':
            writer.write(b'\x05\xff')
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            return

        nmethods = (await reader.read(1))[0]
        methods = await reader.read(nmethods)

        if b'\x00' not in methods:
            writer.write(b'\x05\xff')
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            return

        writer.write(b'\x05\x00')  # no authentication
        await writer.drain()

        # 2. Request details
        ver_cmd_rsv_atyp = await recv_all(reader, 4)
        ver, cmd, rsv, atyp = struct.unpack('!BBBB', ver_cmd_rsv_atyp)

        if ver != 5:
            writer.close()
            await writer.wait_closed()
            return

        if cmd != 1:  # only CONNECT supported
            # Reply: Command not supported
            writer.write(b'\x05\x07\x00\x01\x00\x00\x00\x00\x00\x00')
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            return

        # Parse address
        if atyp == 1:  # IPv4
            addr = socket.inet_ntoa(await recv_all(reader, 4))
        elif atyp == 3:  # Domain
            length = (await reader.read(1))[0]
            addr = (await reader.read(length)).decode()
        elif atyp == 4:  # IPv6
            addr = socket.inet_ntop(socket.AF_INET6, await recv_all(reader, 16))
        else:
            # Address type not supported
            writer.write(b'\x05\x08\x00\x01\x00\x00\x00\x00\x00\x00')
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            return

        port = struct.unpack('!H', await recv_all(reader, 2))[0]

        # 3. Connect to target
        try:
            remote_reader, remote_writer = await asyncio.open_connection(addr, port)
        except Exception:
            # Connection failed
            writer.write(b'\x05\x05\x00\x01\x00\x00\x00\x00\x00\x00')
            await writer.drain()
            writer.close()
            await writer.wait_closed()
            return

        # 4. Reply success to client
        # Bind addr and port set to zeros (0.0.0.0:0)
        writer.write(b'\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00')
        await writer.drain()

        # 5. Relay data between client and remote
        async def relay(reader, writer):
            try:
                while True:
                    data = await reader.read(4096)
                    if not data:
                        break
                    writer.write(data)
                    await writer.drain()
            except Exception:
                pass
            finally:
                try:
                    writer.close()
                    await writer.wait_closed()
                except Exception:
                    pass

        await asyncio.gather(
            relay(reader, remote_writer),
            relay(remote_reader, writer)
        )
    except Exception as e:
        print(f"SOCKS5 handler error: {e}")
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass

async def main():
    server = await asyncio.start_server(handle_socks_client, '127.0.0.1', 1080)
    print("SOCKS5 proxy running on 127.0.0.1:1080")
    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer shutting down.")

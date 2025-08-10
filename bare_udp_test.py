import socket

def send_dns_query():
    server = ('8.8.8.8', 53)  # Google DNS over UDP
    query = (
        b'\xaa\xbb'      # Transaction ID
        b'\x01\x00'      # Standard query
        b'\x00\x01'      # Questions: 1
        b'\x00\x00'      # Answer RRs: 0
        b'\x00\x00'      # Authority RRs: 0
        b'\x00\x00'      # Additional RRs: 0
        b'\x07example'   # Query: example
        b'\x03com'
        b'\x00'          # Null terminator of domain name
        b'\x00\x01'      # Type: A
        b'\x00\x01'      # Class: IN
    )

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2)
    sock.sendto(query, server)
    try:
        data, _ = sock.recvfrom(512)
        print("Received DNS response ({} bytes)".format(len(data)))
    except socket.timeout:
        print("No response received")
    finally:
        sock.close()

if __name__ == "__main__":
    send_dns_query()

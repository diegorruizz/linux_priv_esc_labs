import socket

def main():
    print("[*] Hostname:")
    print(socket.gethostname())

    print("\n[*] Local IP:")
    print(socket.gethostbyname(socket.gethostname()))

    print("\n[*] FQDN:")
    print(socket.getfqdn())

    print("\n[*] DNS lookup (LinuxPrivEscLabs):")
    print(socket.gethostbyname("LinuxPrivEscLabs"))

    print("\n[*] Common service ports:")
    print("HTTP  :", socket.getservbyname("http"))
    print("HTTPS :", socket.getservbyname("https"))
    print("SSH   :", socket.getservbyname("ssh"))
    
if __name__ == "__main__":
    main()

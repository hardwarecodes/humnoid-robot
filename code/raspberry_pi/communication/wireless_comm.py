"""
Wireless Communication Module
WiFi, Bluetooth, and encrypted communication
"""

import socket
import threading
import json
import time
from cryptography.fernet import Fernet

class WiFiServer:
    """WiFi server for robot control"""

    def __init__(self, port=8080, encryption_key=None):
        self.port = port
        self.server_socket = None
        self.running = False
        self.clients = []
        self.encryption_key = encryption_key
        self.cipher = Fernet(encryption_key) if encryption_key else None

    def start(self):
        """Start WiFi server"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', self.port))
        self.server_socket.listen(5)
        self.running = True

        threading.Thread(target=self._accept_clients, daemon=True).start()
        print(f"WiFi server started on port {self.port}")

    def _accept_clients(self):
        while self.running:
            try:
                client, addr = self.server_socket.accept()
                self.clients.append(client)
                print(f"Client connected: {addr}")
                threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()
            except:
                break

    def _handle_client(self, client):
        while self.running:
            try:
                data = client.recv(1024)
                if not data:
                    break
                # Process command
                if self.cipher:
                    data = self.cipher.decrypt(data)
                msg = json.loads(data.decode())
                print(f"Received: {msg}")
            except:
                break
        client.close()

    def broadcast(self, message):
        """Broadcast message to all clients"""
        data = json.dumps(message).encode()
        if self.cipher:
            data = self.cipher.encrypt(data)

        for client in self.clients[:]:
            try:
                client.send(data)
            except:
                self.clients.remove(client)

    def stop(self):
        """Stop server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()


# For full implementation, see code files

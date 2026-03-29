"""
Author: Paul Christian Yee
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

# TODO: Import the required modules (Step ii)
# socket, threading, sqlite3, os, platform, datetime
from asyncio import exceptions
import socket
import threading
import sqlite3
import os
import platform
import datetime

# TODO: Print Python version and OS name (Step iii)
print(f"Python Version: {platform.python_version()}")
print(f"OS Version: {platform.system()}")

# TODO: Create the common_ports dictionary (Step iv)
# Add a 1-line comment above it explaining what it stores

# Stores common network ports with their associated service names
common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}


# TODO: Create the NetworkTool parent class (Step v)
# - Constructor: takes target, stores as private self.__target
# - @property getter for target
# - @target.setter with empty string validation
# - Destructor: prints "NetworkTool instance destroyed"
class NetworkTool:
    def __init__(self, target):
        self._target = target
    
    # Q3: What is the benefit of using @property and @target.setter?
    # TODO: Your 2-4 sentence answer here... (Part 2, Q3)
    # The benefits of using @property and @target.setter is that it allows us to add validation to the target attribute. A good example is we can use @target.setter to check if the target is an empty string and raise an error if it is which helps to prevent errors, making the code more efficient and robust. 
    @property
    def target(self):
        return self._target
    @target.setter
    def target(self, value):
        if value == "":
            print("Error: Target cannot be empty")
            return  # do not set the value
        self._target = value
    
    def __del__(self):
        print("NetworkTool instance destroyed")


# TODO: Create the PortScanner child class that inherits from NetworkTool (Step vi)
# - Constructor: call super().__init__(target), initialize self.scan_results = [], self.lock = threading.Lock()
# - Destructor: print "PortScanner instance destroyed", call super().__del__()
# Q1: How does PortScanner reuse code from NetworkTool?
# TODO: Your 2-4 sentence answer here... (Part 2, Q1)
# PortScanner reuses code from NetworkTool by inheriting from it. Meaning that the PortScanner automatically gets all the methods and attributes of NetworkTool, such as the target attribute and the __init__ and __del__ methods. This reuse of code makes the code more organized and easier to maintain.
class PortScanner(NetworkTool):
    def __init__(self, target):
        super().__init__(target)
        self.scan_results = []
        self.lock = threading.Lock()
    
    def __del__(self):
        print("PortScanner instance destroyed")
        super().__del__()


# - scan_port(self, port):
#     - try-except with socket operations
#     - Create socket, set timeout, connect_ex
#     - Determine Open/Closed status
#     - Look up service name from common_ports (use "Unknown" if not found)
#     - Acquire lock, append (port, status, service_name) tuple, release lock
#     - Close socket in finally block
#     - Catch socket.error, print error message

    # Q4: What would happen without try-except here?
    # TODO: Your 2-4 sentence answer here... (Part 2, Q4)
    # Without try-except, the program would crash if it encounters an error, such as a port that is not open. This would make the program more efficient and powerful.
    def scan_port(self, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target, port))
            if result == 0:
                status = "Open"
            else:
                status = "Closed"
            service_name = common_ports.get(port, "Unknown")
            self.lock.acquire()
            self.scan_results.append((port, status, service_name))
            self.lock.release()
        except socket.error as e:
            print(f"Error scanning port {port}: {e}")
        finally:
            sock.close()



# - get_open_ports(self):
#     - Use list comprehension to return only "Open" results
    def get_open_ports(self):
        return [port for port, status, service in self.scan_results if status == "Open"]

# - scan_range(self, start_port, end_port):
#     - Create threads list
#     - Create Thread for each port targeting scan_port
#     - Start all threads (one loop)
#     - Join all threads (separate loop)
    # Q2: Why do we use threading instead of scanning one port at a time?
    # TODO: Your 2-4 sentence answer here... (Part 2, Q2)
    # In this scenario we use threading to scan multiple ports at same time. This becomes more efficient and faster than scanning one port at a time. 
    def scan_range(self, start_port, end_port):
        threads = []
        for port in range(start_port, end_port + 1):
            thread = threading.Thread(target=self.scan_port, args=(port,))
            threads.append(thread)
            thread.start()
        for thread in threads:
            thread.join()



# TODO: Create save_results(target, results) function (Step vii)
# - Connect to scan_history.db
# - CREATE TABLE IF NOT EXISTS scans (id, target, port, status, service, scan_date)
# - INSERT each result with datetime.datetime.now()
# - Commit, close
# - Wrap in try-except for sqlite3.Error
def save_results(target, results):
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT,
            port INTEGER,
            status TEXT,
            service TEXT,
            scan_date TEXT
        )""")
        for port, status, service in results:
            cursor.execute("INSERT INTO scans (target, port, status, service, scan_date) VALUES (?, ?, ?, ?, ?)", (target, port, status, service, datetime.datetime.now()))
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"Error saving results: {e}")




# TODO: Create load_past_scans() function (Step viii)
# - Connect to scan_history.db
# - SELECT all from scans
# - Print each row in readable format
# - Handle missing table/db: print "No past scans found."
# - Close connection
def load_past_scans():
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM scans")
        rows = cursor.fetchall()
        for row in rows:
            print(row)
        conn.close()
    except sqlite3.Error as e:
        print(f"Error loading past scans: {e}")



# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
    pass
    # TODO: Get user input with try-except (Step ix)
    # - Target IP (default "127.0.0.1" if empty)
    # - Start port (1-1024)
    # - End port (1-1024, >= start port)
    # - Catch ValueError: "Invalid input. Please enter a valid integer."
    # - Range check: "Port must be between 1 and 1024."
    try:
        target = input("Enter target IP (default 127.0.0.1): ")
        if target == "":
            target = "127.0.0.1"
        start_port = int(input("Enter start port (1-1024): "))
        end_port = int(input("Enter end port (1-1024): "))
        if start_port == "" or end_port == "":
            raise ValueError("Invalid input. Please enter a valid integer.")
        if start_port < 1 or start_port > 1024 or end_port < 1 or end_port > 1024 or end_port < start_port:
            raise ValueError("Port must be between 1 and 1024.")
    except ValueError as e:
        print(f"Error: {e}")


    # TODO: After valid input (Step x)
    # - Create PortScanner object
    # - Print "Scanning {target} from port {start} to {end}..."
    # - Call scan_range()
    # - Call get_open_ports() and print results
    # - Print total open ports found
    # - Call save_results()
    # - Ask "Would you like to see past scan history? (yes/no): "
    # - If "yes", call load_past_scans()
    my_scanner = PortScanner(target)
    print(f"Scanning {target} from port {start_port} to {end_port}...")
    my_scanner.scan_range(start_port, end_port)
    open_ports = my_scanner.get_open_ports()
    print(f"Open ports: {open_ports}")
    print(f"Total open ports found: {len(open_ports)}")
    save_results(target, my_scanner.scan_results)
    user_input = input("Would you like to see past scan history? (yes/no): ")
    if user_input.lower() == "yes":
        load_past_scans()
    
    
    


# Q5: New Feature Proposal
# TODO: Your 2-3 sentence description here... (Part 2, Q5)
# A feature that I propose is to allow user to pass in a category of ports to scan, such as "web" for web ports, "database" for database ports, etc. It would use a list comprehension to filter the ports based on the category.

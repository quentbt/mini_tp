import paramiko

def ssh_connect(address, port, username, password):
    """Establish an SSH connection to the specified address and port."""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(hostname=address, port=port, username=username, password=password)
        print("Connection established successfully.")
        return client
    except paramiko.SSHException as e:
        print(f"SSH connection failed: {e}")
        return None
import connection
import yaml


def inventory_load():
    """Load inventory from a YAML file."""

    with open('inventory.yml', 'r') as file:
        inventory = yaml.safe_load(file)

        print(inventory)

    password = inventory["hosts"]["webserver"]['identifier']['ssh_password']

    connect = connection.ssh_connect(
        address=inventory['hosts']['webserver']['ssh_address'],
        port=inventory['hosts']['webserver']['ssh_port'],
        username=inventory['hosts']['webserver']['identifier']['ssh_user'],
        password=inventory['hosts']['webserver']['identifier']['ssh_password']
    )
        
    return connect, password
    
def todos_load():
    """Load todos from a YAML file."""

    ssh_command, password = inventory_load()
    print(password)

    with open('todos.yml', 'r') as file:
        todos = yaml.safe_load(file)

    for todo in todos:
        module = todo.get('module')
        params = todo.get('params', {})

        print(f"\n Module: {module}")

        if module == 'command':
            command = params.get('command')
            if command:
                stdin, stdout, stderr = ssh_command.exec_command(command)
            else:
                print("Aucun 'command' trouvé dans les paramètres.")
                continue

        elif module == 'apt':
            name = params.get('name')
            cmd = f"sudo -S {module} install -y {name}"

            stdin, stdout, stderr = ssh_command.exec_command(cmd, get_pty=True)
            stdin.write(password + '\n')
            stdin.flush()

        # ===========================================================================

        elif module == 'sysctl':
            attribute = params.get('attribute')
            value = params.get('value')

            permanent = params.get('permanent')

            if permanent:
                cmd = f"sudo -S {module} -w {attribute}=1024"
            else:
                cmd = f"sudo -S {module} {attribute}={value}"
            stdin, stdout, stderr = ssh_command.exec_command(cmd, get_pty=True)
            stdin.write(password + '\n')
            stdin.flush()

        # elif module == 'service':
        #     name = params.get('name')
        #     state = params.get('state')
        #     if state == 'started':
        #         cmd = f"sudo -S systemctl start {name}"
        #     elif state == 'stopped':
        #         cmd = f"sudo -S systemctl stop {name}"
        #     else:
        #         print(f"⚠️ État '{state}' non reconnu pour service.")
        #         continue
        #     stdin, stdout, stderr = ssh_command.exec_command(cmd)

        # elif module == 'copy':
        #     src = params.get('src')
        #     dest = params.get('dest')
        #     cmd = f"echo | sudo -S cp {src} {dest}"
        #     stdin, stdout, stderr = ssh_command.exec_command(cmd)

        else:
            print(f"⚠️ Module inconnu : {module}")
            continue

        # Lecture des sorties
        print("STDOUT:")
        print(stdout.read().decode("utf-8"))
        print("STDERR:")
        print(stderr.read().decode("utf-8"))

    ssh_command.close()


if __name__ == "__main__":
    todos_load()

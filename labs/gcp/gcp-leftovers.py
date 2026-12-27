"""Apply a delete list to the documented inventory and print the names that remain.
There is no delete-build command. A Cloud Build record cannot be deleted.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INVENTORY = json.loads((HERE / 'gcp-inventory.json').read_text())

# Each command removes the names it covers. delete-service also removes the revision.
COMMANDS = {
    'delete-service': ['service', 'revision'],
    'delete-image': ['image'],
    'delete-repository': ['repository'],
    'delete-bucket': ['bucket'],
    'delete-logs': ['logs'],
}


def remaining(commands):
    left = []
    removed = set()
    for command in commands:
        if command not in COMMANDS:
            raise SystemExit('unknown command: %s' % command)
        removed.update(COMMANDS[command])
    order = ['service', 'revision', 'image', 'repository', 'bucket', 'build', 'logs']
    for key in order:
        if key in removed:
            continue
        value = INVENTORY[key]
        if isinstance(value, list):
            left.extend(value)
        else:
            left.append(value)
    return left


def main():
    names = remaining(sys.argv[1:])
    if names:
        print('left: ' + ', '.join(names))
    else:
        print('left: none')


if __name__ == '__main__':
    main()

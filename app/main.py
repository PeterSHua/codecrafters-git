import sys
import os
import zlib
import hashlib
from pathlib import Path

def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the code below to pass the first stage

    command = sys.argv[1]
    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif command == "cat-file":
        with open(f".git/objects/{sys.argv[3][:2]}/{sys.argv[3][2:]}", mode='rb') as f:
           data = zlib.decompress(f.read())
        header, content = data.split(b'\x00', 1)
        print(content.decode('utf-8'), end='')
        # open file stream by hash
        # uncompress file
        # connect to terminal file stream printf
    elif command == 'hash-object':
        # calc size of file contents
        filesize = os.path.getsize(sys.argv[3])
        # hash size null byte contents
        m = hashlib.sha1()
        blob_part = f'blob {filesize}'.encode('utf-8')

        with open(sys.argv[3], mode='rb') as f:
            m.update(blob_part)
            m.update(b'\x00')
            m.update(f.read())
        print(m.hexdigest())

        # zlib compress the contents
        compressed = zlib.compress(m.digest())

        git_folder = m.hexdigest()[:2]
        git_file = m.hexdigest()[2:]

        file_path = Path(f'.git/objects/{git_folder}/{git_file}')
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'wb') as f:
            f.write(compressed)
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()

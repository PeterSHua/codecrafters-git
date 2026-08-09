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
            content = f.read()
        store = blob_part + b'\x00' + content
        m.update(store)
        print(m.hexdigest())

        # zlib compress the full object (header + content), not the hash
        compressed = zlib.compress(store)

        git_folder = m.hexdigest()[:2]
        git_file = m.hexdigest()[2:]

        file_path = Path(f'.git/objects/{git_folder}/{git_file}')
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'wb') as f:
            f.write(compressed)
    elif command == 'ls-tree':
        tree_sha_idx = 2
        if sys.argv[2] == '--name-only':
            tree_sha_idx = 3

        tree_sha = sys.argv[tree_sha_idx]
        git_folder = sys.argv[tree_sha_idx][:2]
        git_file = sys.argv[tree_sha_idx][2:]
        file_path = Path(f'.git/objects/{git_folder}/{git_file}')

        with open(file_path, 'rb') as f:
            decompressed = zlib.decompress(f.read())
#               tree <size>\0
#   <mode> <name>\0<20_byte_sha>
#   <mode> <name>\0<20_byte_sha>
        git_tree = decompressed.split(b'\x00')

        header = git_tree[0]
        git_tree_body = b'\x00'.join(git_tree[1:])

        parse_section = 'mode'
        mode = b""
        file_name = b""
        file_sha1 = b""
        file_sha1_len = 0

        git_tree_files = {}

        for idx, _ in enumerate(git_tree_body):
            byte = git_tree_body[idx:idx+1]
            if parse_section == 'mode':
                if byte == b' ':
                    parse_section = 'name'
                    continue
                mode += byte
                continue
            elif parse_section == 'name':
                if byte == b'\x00':
                    parse_section = 'sha1'
                    continue
                file_name += byte
            else:
                file_sha1_len += 1
                file_sha1 += byte
                if file_sha1_len >= 20:
                    git_tree_files[file_name.decode('utf-8')] = [mode.decode('utf-8'), file_sha1.hex()]
                    mode = b""
                    file_name = b""
                    file_sha1 = b""
                    file_sha1_len = 0
                    parse_section = 'mode'

        if sys.argv[2] == '--name-only':
            for file_name, mode_sha1 in git_tree_files.items():
                print(file_name)
        else:
            sorted_file_names = sorted(git_tree_files.keys())
            for file_name in sorted_file_names:
                mode_sha1 = git_tree_files[file_name]
                mode = mode_sha1[0]

                if len(mode) < 6:
                    mode = '0' + mode

                sha1 = mode_sha1[1]

                path = Path(file_name)
                blob_type = 'blob'
                if path.is_dir():
                    blob_type = 'tree'

                print(f'{mode} {blob_type} {sha1}    {file_name}')




    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()

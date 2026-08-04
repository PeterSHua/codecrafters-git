import sys
import os
import zlib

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
        file_content = data.decode('utf-8')
        contents = file_content.split(' ')
        file_type = contents[0]
        file_contents = ' '.join(contents[1:])


        output_len = ''
        idx = 0

        while idx < len(file_contents):
            if not file_contents[idx].isalnum():
                break

            output_len += file_contents[idx]
            idx += 1

        output = file_contents[idx + 1:]

        print(output, end='')
        # open file stream by hash
        # uncompress file
        # connect to terminal file stream printf
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()

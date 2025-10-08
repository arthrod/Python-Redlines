import subprocess
import os
import tarfile
import zipfile


def get_version():
    """
    Extracts the version from the specified __about__.py file.
    """
    about = {}
    with open('./src/python_redlines/__about__.py') as f:
        exec(f.read(), about)
    return about['__version__']


def run_command(command):
    """
    Runs a shell command and prints its output.
    """
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for line in process.stdout:
        print(line.decode().strip())
    process.communicate()
    if process.returncode != 0:
        raise subprocess.CalledProcessError(process.returncode, command)


def compress_files(source_dir, target_file, arcname=None):
    """
    Compresses files in the specified directory into a tar.gz or zip file.
    """
    if not arcname:
        arcname = os.path.basename(source_dir)

    print(f"Compressing {source_dir} to {target_file} with arcname {arcname}")

    if target_file.endswith('.tar.gz'):
        with tarfile.open(target_file, "w:gz") as tar:
            tar.add(source_dir, arcname=arcname)
    elif target_file.endswith('.zip'):
        with zipfile.ZipFile(target_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    zip_path = os.path.join(arcname, os.path.relpath(file_path, source_dir))
                    zipf.write(file_path, zip_path)


def cleanup_old_builds(dist_dir, current_version):
    """
    Deletes any build files ending in .zip or .tar.gz in the dist_dir with a different version tag.
    """
    if not os.path.exists(dist_dir):
        return
    for file in os.listdir(dist_dir):
        if not file.endswith((f'{current_version}.zip', f'{current_version}.tar.gz', '.gitignore')):
            file_path = os.path.join(dist_dir, file)
            os.remove(file_path)
            print(f"Deleted old build file: {file}")


def main():
    version = get_version()
    print(f"Version: {version}")

    dist_dir = "./src/python_redlines/dist/"
    if not os.path.exists(dist_dir):
        os.makedirs(dist_dir)

    platforms = {
        "linux-x64": "tar.gz",
        "linux-arm64": "tar.gz",
        "win-x64": "zip",
        "win-arm64": "zip",
        "osx-x64": "tar.gz",
        "osx-arm64": "tar.gz",
    }

    for platform, ext in platforms.items():
        print(f"Building for {platform}...")
        try:
            run_command(f'dotnet publish ./csproj -c Release -r {platform} --self-contained')

            build_dir = f'./csproj/bin/Release/net8.0/{platform}/publish'

            # The name of the archive file should match what engines.py expects
            dist_filename = f"{platform}-{version}.{ext}"
            if platform.startswith('win-'):
                 dist_filename = f"win-{platform.split('-')[1]}-{version}.{ext}"
            elif platform.startswith('osx-'):
                 dist_filename = f"osx-{platform.split('-')[1]}-{version}.{ext}"

            # The directory name inside the archive should match what engines.py expects
            arcname = platform
            if platform.startswith('win-'):
                arcname = 'win-' + platform.split('-')[1]
            elif platform.startswith('osx-'):
                arcname = 'osx-' + platform.split('-')[1]

            compress_files(build_dir, f"{dist_dir}/{dist_filename}", arcname=arcname)
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"Failed to build for {platform}: {e}")
            # Continue to next platform
            continue

    cleanup_old_builds(dist_dir, version)

    print("Build and compression complete.")


if __name__ == "__main__":
    main()
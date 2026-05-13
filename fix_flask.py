# fix_flask.py
import subprocess
import sys

def fix_flask():
    print("Fixing Flask installation...")
    
    # Uninstall problematic packages
    packages = ['flask', 'werkzeug', 'jinja2', 'itsdangerous', 'click', 'markupsafe']
    
    for package in packages:
        subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', package])
    
    # Clear cache
    subprocess.run([sys.executable, '-m', 'pip', 'cache', 'purge'])
    
    # Reinstall Flask
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'flask==2.3.3'])
    
    print("Flask fixed successfully!")
    print("Now run: python app.py")

if __name__ == "__main__":
    fix_flask()
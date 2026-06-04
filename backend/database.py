import sqlite3
import docker
import time
from pathlib import Path
from passlib.hash import bcrypt
from concurrent.futures import ThreadPoolExecutor

DB_PATH = Path("./db/database.db")

def build_single_image(lab_path):
    for attempt in range(0, 10):
        try:
            docker_client = docker.from_env()
            docker_client.images.build(path=str(lab_path), tag=lab_path.name)
            print(f"\033[92m[+] Image {lab_path.name} built successfully!\033[0m")
            break
        except Exception as e:
            if attempt == 9:
                print(f"\033[91m[-] Build failed for image {lab_path.name}: {e}\033[0m")
            else:
                print(f"\033[93m[!] Attempt {attempt + 1} failed for {lab_path.name}, retrying...\033[0m")
                time.sleep(attempt)

def build_lab_images():
    lab_paths = [
        Path("./labs/easy/lab1"),
        Path("./labs/easy/lab2"),
        Path("./labs/easy/lab3"),
        Path("./labs/easy/lab4"),
        Path("./labs/easy/lab5"),
        Path("./labs/easy/lab6"),
        Path("./labs/easy/lab7"),
        Path("./labs/easy/lab8"),
        Path("./labs/easy/lab9"),
        Path("./labs/easy/lab10"),
        Path("./labs/medium/lab11"),
        Path("./labs/medium/lab12"),
        Path("./labs/medium/lab13"),
        Path("./labs/medium/lab14"),
        Path("./labs/medium/lab15"),
        Path("./labs/medium/lab16"),
        Path("./labs/medium/lab17"),
        Path("./labs/medium/lab18"),
        Path("./labs/medium/lab19"),
        Path("./labs/medium/lab20"),
        Path("./labs/medium/lab21"),
        Path("./labs/hard/lab22"),
        Path("./labs/hard/lab23"),
        Path("./labs/hard/lab24")
    ]

    with ThreadPoolExecutor(max_workers=10) as executor:
        executor.map(build_single_image, lab_paths)
        
def add_lab(name, description, difficulty, points, docker_image, lab_id, flag, guide_file_path):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO labs (name, description, difficulty, points, docker_image, flag_hash) VALUES (?, ?, ?, ?, ?, ?)",
            (name, description, difficulty, points, docker_image, bcrypt.hash(flag))
        )
        cursor.execute(
            "INSERT OR IGNORE INTO guides (lab_id, file_path) VALUES (?, ?)",
            (lab_id, guide_file_path)
        )

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Construir imágenes de los labs
    build_lab_images()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()

        # Crear tablas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                points INTEGER NOT NULL DEFAULT 0
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pending_registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                expires_at DATETIME NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL,
                code_hash TEXTO NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME NOT NULL,
                used INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS labs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                difficulty TEXT CHECK(difficulty IN ('Easy','Medium','Hard')),
                points INTEGER NOT NULL DEFAULT 0,
                docker_image TEXT NOT NULL,
                flag_hash TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );               
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS guides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lab_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (lab_id) REFERENCES labs(id) ON DELETE CASCADE
            );               
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_lab_progress (
                user_id INTEGER NOT NULL,
                lab_id INTEGER NOT NULL,
                solved INTEGER NOT NULL DEFAULT 0,
                solved_at DATETIME,
                PRIMARY KEY (user_id, lab_id),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (lab_id) REFERENCES labs(id) ON DELETE CASCADE
            );               
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS active_labs (
                user_id INTEGER NOT NULL,
                lab_id INTEGER NOT NULL,
                container_id TEXT NOT NULL,
                PRIMARY KEY (user_id, lab_id),
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY(lab_id) REFERENCES labs(id) ON DELETE CASCADE
            );               
        """)
        
        # Insertar datos de los laboratorios
        add_lab(
            "Credential Reuse",
            "Users often reuse the same password across multiple accounts...",
            "Easy",
            25,
            "lab1",
            1,
            "FLAG{4513846c78d42a5cdbcafec202e069c7}",
            "./static/guides/Credential_Reuse.pdf"
        )
        
        add_lab(
            "Exposed Credentials in Environment Variables",
            "Credentials are sometimes stored in plain text in environment variables by careless users or scripts...",
            "Easy",
            25,
            "lab2",
            2,
            "FLAG{612af2ca96e7764a5d9c26bbe4bd56fb}",
            "./static/guides/Exposed_Credentials_in_Environment_Variables.pdf"
        )
        
        add_lab(
            "Exposed Credentials in System Files",
            "System files may contain sensitive information such as credentials stored in plain text...",
            "Easy",
            25,
            "lab3",
            3,
            "FLAG{8dfdbcec0aadc915543e537b24c5a29c}",
            "./static/guides/Exposed_Credentials_in_System_Files.pdf"
        )
        
        add_lab(
            "Exposed Credentials in Bash History",
            "Bash keeps a record of every command a user has typed. Sometimes sensitive commands are never meant to be remembered...",
            "Easy",
            25,
            "lab4",
            4,
            "FLAG{593ac500154608c33cf892727416fa2a}",
            "./static/guides/Exposed_Credentials_in_Bash_History.pdf"
        )
        
        add_lab(
            "Exposed Backup Files",
            "Applications often create config backups that if misplaced or mispermissioned can easily expose sensitive data...",
            "Easy",
            25,
            "lab5",
            5,
            "FLAG{07865e834f4e2ceea9f2142a88dff4d8}",
            "./static/guides/Exposed_Backup_Files.pdf"
        )
        
        add_lab(
            "Writable /etc/passwd",
            "File permissions are a critical part of Linux security. When sensitive system files are left writable by mistake, the consequences can be severe...",
            "Easy",
            25,
            "lab6",
            6,
            "FLAG{4fe8b58b5577c6f930419bc19344c400}",
            "./static/guides/Writable_etcpasswd.pdf"
        )
        
        add_lab(
            "Readable /etc/shadow",
            "Hashed passwords are only as safe as the file that stores them. A careless permission change can turn a one-way function into an open secret...",
            "Easy",
            25,
            "lab7",
            7,
            "FLAG{577b7bf5e25a61df80fdc0dcdfdc2040}",
            "./static/guides/Readable_etcshadow.pdf"
        )
        
        add_lab(
            "Sudo Group Membership",
            "Sometimes a careless group assignment leaves a quiet path open, waiting for someone to notice...",
            "Easy",
            25,
            "lab8",
            8,
            "FLAG{29df76ba9da7335b1106cfd3c9bd9d28}",
            "./static/guides/Sudo_Group_Membership.pdf"
        )
        
        add_lab(
            "Misconfigured Sudoers File",
            "Sudo does not always mean full access. But a single poorly chosen command can be just as dangerous as handing over the keys to root...",
            "Easy",
            25,
            "lab9",
            9,
            "FLAG{f68fd048110903c7e151fb0351e11787}",
            "./static/guides/Misconfigured_Sudoers_File.pdf"
        )
        
        add_lab(
            "su Bruteforce",
            "Passwords are meant to protect, but repeated attempts can quietly chip away at their defenses, revealing what was once out of reach...",
            "Easy",
            25,
            "lab10",
            10,
            "FLAG{9e3be82877d8e8318e70657b44e0835d}",
            "./static/guides/su_Bruteforce.pdf"
        )
        
        add_lab(
            "Symbolic Links",
            "Symbolic links can quietly point somewhere else, and if followed without verification, it may reveal more than intended...",
            "Medium",
            50,
            "lab11",
            11,
            "FLAG{013146d65009c0e3ab0750270e4bafc4}",
            "./static/guides/Symbolic_Links.pdf"
        )
        
        add_lab(
            "SUID Binaries",
            "Some binaries are more powerful than they look. When the SUID bit is set on the wrong executable, a regular user can do a lot more than anyone intended...",
            "Medium",
            50,
            "lab12",
            12,
            "FLAG{107c48a5cad86ea5c5a1a7c8efaa238a}",
            "./static/guides/SUID_Binaries.pdf"
        )
        
        add_lab(
            "Binaries with Capabilities",
            "Some binaries hold secret powers. With the right capabilities, a regular user can gain more than they bargained for...",
            "Medium",
            50,
            "lab13",
            13,
            "FLAG{a4ab99222bcd99a35398dd42acab31dd}",
            "./static/guides/Binaries_with_Capabilities.pdf"
        )
        
        add_lab(
            "Command Injection",
            "Improperly sanitized user inputs can sometimes lead to unexpected results, allowing attackers to run unintended commands within a system...",
            "Medium",
            50,
            "lab14",
            14,
            "FLAG{318d069f7baf38141a567625f2681d61}",
            "./static/guides/Command_Injection.pdf"
        )
        
        add_lab(
            "Relative Path Calls",
            "What gets executed may depend on your location. Choose it wisely, because sometimes being in the right place is all it takes to change the outcome...",
            "Medium",
            50,
            "lab15",
            15,
            "FLAG{daf67742b58e2d6e752b5f2fac296b15}",
            "./static/guides/Relative_Path_Calls.pdf"
        )
        
        add_lab(
            "Path Hijacking",
            "When a privileged program calls commands without absolute paths, location matters more than you think. Can you change the path to hijack the execution and gain control?",
            "Medium",
            50,
            "lab16",
            16,
            "FLAG{84207f28b6d4995b3a2c8f999ad2b184}",
            "./static/guides/Path_Hijacking.pdf"
        )
        
        add_lab(
            "Python Library Hijacking",
            "Sometimes, the danger isn't in your code, but in what gets imported. A familiar name in the wrong place can change everything...",
            "Medium",
            50,
            "lab17",
            17,
            "FLAG{6c1a2d3f5cdb61539adf2c98ceb6a803}",
            "./static/guides/Python_Library_Hijacking.pdf"
        )
        
        add_lab(
            "Exposed SSH Private Key",
            "Some keys are meant to stay hidden. When sensitive material becomes readable, access is no longer a barrier...",
            "Medium",
            50,
            "lab18",
            18,
            "FLAG{d91bfbbab6ad7d0d612d4dab3ce15d8c}",
            "./static/guides/Exposed_SSH_Private_Keys.pdf"
        )
        
        add_lab(
            "Cron Jobs",
            "Automated tasks run quietly in the background. If you can influence what they execute, something unintended may follow...",
            "Medium",
            50,
            "lab19",
            19,
            "FLAG{c7ab29515210933f3f28033a15c63973}",
            "./static/guides/Cron_Jobs.pdf"
        )
        
        add_lab(
            "Wildcard Injection",
            "Some commands trust filenames more than they should. When wildcards expand automatically, specially crafted files may alter the behavior of privileged operations...",
            "Medium",
            50,
            "lab20",
            20,
            "FLAG{2bd8be910150d83830c79554fe9b35e6}",
            "./static/guides/Wildcard_Injection.pdf"
        )
        
        add_lab(
            "Disk Group Membership",
            "Sometimes the smallest permissions can hide the largest secrets. With careful exploration, even a seemingly ordinary group membership can open doors to unexpected access...",
            "Medium",
            50,
            "lab21",
            21,
            "FLAG{6e67e074147eeae262a6fc60a010b5e8}",
            "./static/guides/Disk_Group_Membership.pdf"
        )
        
        add_lab(
            "Buffer Overflow (32 bits): ret2win",
            "Sometimes trusting user input too much can overwrite more than expected. A carefully crafted payload may redirect execution flow somewhere far more interesting...",
            "Hard",
            100,
            "lab22",
            22,
            "FLAG{d616969d6ca33922c7cfa679f59a9341}",
            "./static/guides/Buffer_Overflow_32_bits_ret2win.pdf"
        )
        
        add_lab(
            "Time-of-Check to Time-of-Use (TOCTOU)",
            "Race conditions are often invisible until timing becomes part of the attack. A tiny gap between validation and action can be enough to change everything...",
            "Hard",
            100,
            "lab23",
            23,
            "FLAG{808e3ff34a32e42b709be69563a7d8b6}",
            "./static/guides/Time-of-Check_to_Time-of-Use.pdf"
        )
        
        add_lab(
            "Shared Library Hijacking",
            "When a privileged program loads the wrong library, a quiet impostor can take control...",
            "Hard",
            100,
            "lab24",
            24,
            "FLAG{768b12c76d3f6117cb53e27402afc489}",
            "./static/guides/Shared_Library_Hijacking.pdf"
        )
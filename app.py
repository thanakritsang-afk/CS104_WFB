from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'esports_secret_key_cs104'
DATABASE = os.path.join(os.path.dirname(__file__), 'esports.db')

# ─── DB HELPERS ────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS teams (
            team_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL UNIQUE,
            tag         TEXT    NOT NULL,
            country     TEXT    NOT NULL,
            founded_year INTEGER NOT NULL,
            sponsor     TEXT,
            budget      REAL    NOT NULL DEFAULT 0,
            win_rate    REAL    NOT NULL DEFAULT 0.0,
            description TEXT,
            contact_email TEXT  NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'Active'
        );
        CREATE TABLE IF NOT EXISTS coaches (
            coach_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id         INTEGER NOT NULL,
            name            TEXT    NOT NULL,
            specialty       TEXT    NOT NULL,
            nationality     TEXT    NOT NULL,
            experience_years INTEGER NOT NULL,
            salary          REAL    NOT NULL,
            join_date       TEXT    NOT NULL,
            certification   TEXT,
            contact_phone   TEXT,
            FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS players (
            player_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id     INTEGER NOT NULL,
            nickname    TEXT    NOT NULL UNIQUE,
            real_name   TEXT    NOT NULL,
            role        TEXT    NOT NULL,
            age         INTEGER NOT NULL,
            nationality TEXT    NOT NULL,
            salary      REAL    NOT NULL,
            join_date   TEXT    NOT NULL,
            rating      REAL    NOT NULL DEFAULT 1.0,
            FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS gear (
            gear_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            brand           TEXT    NOT NULL,
            model           TEXT    NOT NULL,
            type            TEXT    NOT NULL,
            price           REAL    NOT NULL,
            stock           INTEGER NOT NULL DEFAULT 0,
            description     TEXT,
            warranty_months INTEGER NOT NULL DEFAULT 12,
            purchased_date  TEXT    NOT NULL,
            supplier        TEXT    NOT NULL
        );
        CREATE TABLE IF NOT EXISTS player_gear (
            assignment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id       INTEGER NOT NULL,
            gear_id         INTEGER NOT NULL,
            assigned_date   TEXT    NOT NULL,
            condition       TEXT    NOT NULL DEFAULT 'Good',
            notes           TEXT,
            FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE,
            FOREIGN KEY (gear_id)   REFERENCES gear(gear_id)      ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS tournaments (
            tournament_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT    NOT NULL,
            game            TEXT    NOT NULL,
            prize_pool      REAL    NOT NULL,
            start_date      TEXT    NOT NULL,
            end_date        TEXT    NOT NULL,
            location        TEXT    NOT NULL,
            organizer       TEXT    NOT NULL,
            format          TEXT    NOT NULL,
            status          TEXT    NOT NULL DEFAULT 'Upcoming'
        );
        CREATE TABLE IF NOT EXISTS match_results (
            result_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            tournament_id   INTEGER NOT NULL,
            team_id         INTEGER NOT NULL,
            opponent        TEXT    NOT NULL,
            score_our       INTEGER NOT NULL,
            score_opponent  INTEGER NOT NULL,
            match_date      TEXT    NOT NULL,
            stage           TEXT    NOT NULL,
            mvp_player_id   INTEGER,
            notes           TEXT,
            FOREIGN KEY (tournament_id)  REFERENCES tournaments(tournament_id) ON DELETE CASCADE,
            FOREIGN KEY (team_id)        REFERENCES teams(team_id)             ON DELETE CASCADE,
            FOREIGN KEY (mvp_player_id)  REFERENCES players(player_id)         ON DELETE SET NULL
        );
    ''')

    # ── SEED if empty ──────────────────────────────────────────────────────────
    if c.execute("SELECT COUNT(*) FROM teams").fetchone()[0] > 0:
        conn.close()
        return

    # Teams (11 rows)
    c.executemany("INSERT INTO teams (name,tag,country,founded_year,sponsor,budget,win_rate,description,contact_email,status) VALUES (?,?,?,?,?,?,?,?,?,?)", [
        ('Thunder Wolves','TWF','Thailand',2019,'ASUS ROG',500000,72.5,'ทีม esports ระดับแนวหน้าของไทย','contact@thunderwolves.gg','Active'),
        ('Neon Dragons','NDG','Thailand',2020,'Razer',450000,68.3,'ทีมดาวรุ่งแห่งปีจากกรุงเทพ','info@neondragons.gg','Active'),
        ('Pixel Sharks','PSK','Thailand',2018,'Logitech',600000,75.0,'แชมป์ระดับเอเชียตะวันออกเฉียงใต้','shark@pixelsharks.gg','Active'),
        ('Shadow Foxes','SFX','Vietnam',2021,'HyperX',380000,61.8,'ทีมอันดับต้นๆ จากเวียดนาม','hello@shadowfoxes.vn','Active'),
        ('Steel Hawks','STH','Philippines',2019,'MSI',420000,65.0,'ทีมแกร่งจากฟิลิปปินส์','steel@steelhawks.ph','Active'),
        ('Cyber Lynx','CBL','Thailand',2022,'Corsair',300000,58.2,'ทีมน้องใหม่ไฟแรงจากเชียงใหม่','cyber@cyberlynx.gg','Active'),
        ('Aurora Knights','ARK','Malaysia',2020,'SteelSeries',410000,63.7,'ทีมแชมป์มาเลเซีย','ark@auroraknights.my','Active'),
        ('Blaze Tigers','BLT','Thailand',2017,'Zowie',550000,70.1,'ทีมเก๋าเกมจากไทย','blaze@blazetigers.gg','Active'),
        ('Dark Matter','DKM','Indonesia',2021,'ASUS ROG',360000,59.5,'ทีมเกิดใหม่พลังมหาศาลจากอินโดนีเซีย','dark@darkmatter.id','Active'),
        ('Crimson Blades','CRB','Singapore',2018,'Razer',480000,69.4,'ทีมระดับสิงคโปร์','blade@crimsonblades.sg','Active'),
        ('Phantom Squad','PHQ','Thailand',2023,'Logitech',250000,52.0,'ทีมใหม่ล่าสุดจากกรุงเทพ','phantom@phantomsquad.gg','Inactive'),
    ])

    # Coaches (11 rows)
    c.executemany("INSERT INTO coaches (team_id,name,specialty,nationality,experience_years,salary,join_date,certification,contact_phone) VALUES (?,?,?,?,?,?,?,?,?)", [
        (1,'Coach Somchai','Strategy & Macro','Thai',8,80000,'2019-03-01','ESL Certified Coach','081-111-0001'),
        (1,'Coach Arisa','Mental Performance','Thai',5,60000,'2020-06-15','Sports Psychologist','081-111-0002'),
        (2,'Coach Thanakorn','Aim Training','Thai',6,70000,'2020-01-10','Aim Lab Trainer','082-222-0001'),
        (3,'Coach VietAnh','Tactical Analysis','Vietnamese',10,90000,'2018-02-20','IESF Certified','083-333-0001'),
        (4,'Coach Rizal','Team Synergy','Filipino',7,75000,'2019-07-01','Team Builder Cert','084-444-0001'),
        (5,'Coach Nucharee','Draft Analysis','Thai',4,55000,'2022-05-01','Game Analyst','085-555-0001'),
        (6,'Coach Hafiz','Individual Coaching','Malaysian',9,85000,'2020-03-15','Pro Player Ret.','086-666-0001'),
        (7,'Coach Prayoon','Map Control','Thai',11,95000,'2017-09-01','Senior ESL Coach','087-777-0001'),
        (8,'Coach Budi','Rotation Timing','Indonesian',5,58000,'2021-11-01','DotA Specialist','088-888-0001'),
        (9,'Coach Wei Xian','Vision Control','Singaporean',7,72000,'2018-06-01','SEACE Certified','089-999-0001'),
        (10,'Coach Pattarapol','Physical Fitness','Thai',3,45000,'2023-01-15','Sports Trainer','080-000-0001'),
    ])

    # Players (12 rows)
    c.executemany("INSERT INTO players (team_id,nickname,real_name,role,age,nationality,salary,join_date,rating) VALUES (?,?,?,?,?,?,?,?,?)", [
        (1,'ThunderKing','Nattaphon Jaidee','Captain / IGL',23,'Thai',120000,'2019-04-01',1.42),
        (1,'WolfFang','Sirichai Boonsri','Entry Fragger',21,'Thai',100000,'2020-01-15',1.38),
        (2,'NeonBlade','Thanakrit Songsri','AWPer',22,'Thai',110000,'2020-02-10',1.45),
        (2,'DragonFire','Phumin Chalermsri','Support',20,'Thai',85000,'2021-03-20',1.22),
        (3,'SharkByte','Nguyen Van Minh','Entry Fragger',24,'Vietnamese',115000,'2018-05-01',1.51),
        (3,'PixelStorm','Trần Minh Khoa','Rifler',22,'Vietnamese',95000,'2019-08-10',1.33),
        (4,'ShadowBolt','Juan dela Cruz','Lurker',25,'Filipino',90000,'2019-09-01',1.29),
        (5,'LynxClaw','Wichayut Kaewpong','Support',19,'Thai',70000,'2022-06-01',1.15),
        (6,'AuroraX','Ahmad Hafiz','Mid Laner',23,'Malaysian',105000,'2020-04-15',1.37),
        (7,'BlazeKing','Chaiyaphum Sriwan','Top Laner',26,'Thai',130000,'2017-10-01',1.55),
        (8,'DarkPulse','Budi Santoso','Jungler',22,'Indonesian',88000,'2021-12-01',1.28),
        (9,'CrimsonAce','Chen Wei Liang','Bot Laner',24,'Singaporean',112000,'2018-07-01',1.43),
    ])

    # Gear (12 rows)
    c.executemany("INSERT INTO gear (brand,model,type,price,stock,description,warranty_months,purchased_date,supplier) VALUES (?,?,?,?,?,?,?,?,?)", [
        ('Logitech','G Pro X Superlight 2','Mouse',4500,20,'Wireless gaming mouse 60g',24,'2024-01-10','IT Gadget Thailand'),
        ('Razer','BlackWidow V4 Pro','Keyboard',7800,15,'Mechanical keyboard with Razer Yellow switch',12,'2024-01-10','Razer Thailand'),
        ('ASUS ROG','Swift Pro PG248QP','Monitor',28000,10,'360Hz 1080p E-Sports monitor',24,'2024-02-01','ASUS Thailand'),
        ('HyperX','Cloud Alpha Wireless','Headset',5200,25,'Wireless headset 300hr battery',12,'2024-01-15','JIB Computer'),
        ('SteelSeries','Arctis Nova Pro','Headset',8900,8,'Hi-Res audio dual-wireless headset',24,'2024-01-20','Advice'),
        ('Corsair','K100 RGB','Keyboard',9500,12,'Optical-mechanical flagship keyboard',12,'2024-02-10','Banana IT'),
        ('Zowie','EC2-CW','Mouse',3200,30,'Ergonomic wireless gaming mouse',12,'2024-01-05','IT Gadget Thailand'),
        ('MSI','Optix MAG274QRF','Monitor',18500,6,'27" 165Hz QHD gaming monitor',24,'2024-02-15','JIB Computer'),
        ('Logitech','G435','Headset',2800,40,'Lightweight wireless headset',12,'2024-03-01','IT Gadget Thailand'),
        ('Razer','Viper V3 HyperSpeed','Mouse',3600,18,'Wireless ultralight mouse',12,'2024-02-20','Razer Thailand'),
        ('ASUS ROG','Claymore II','Keyboard',6900,10,'Wireless TKL mechanical keyboard',12,'2024-03-05','ASUS Thailand'),
        ('HyperX','Pulsefire Haste 2','Mouse',2200,35,'Lightweight honeycomb mouse',12,'2024-03-10','Advice'),
    ])

    # Player Gear (12 rows)
    c.executemany("INSERT INTO player_gear (player_id,gear_id,assigned_date,condition,notes) VALUES (?,?,?,?,?)", [
        (1,1,'2024-01-15','Excellent','Primary mouse สำหรับ Captain'),
        (1,2,'2024-01-15','Good','Keyboard หลักของ ThunderKing'),
        (2,7,'2024-02-01','Good','Zowie เหมาะกับ playstyle ของ WolfFang'),
        (3,10,'2024-02-10','Excellent','Razer Viper สำหรับ AWPer'),
        (3,6,'2024-02-10','Good','Keyboard flagship สำหรับ NeonBlade'),
        (4,9,'2024-03-01','Good','Headset lightweight สำหรับ DragonFire'),
        (5,1,'2024-01-20','Excellent','G Pro X สำหรับ SharkByte Entry'),
        (6,4,'2024-02-05','Good','HyperX Cloud สำหรับ ShadowBolt'),
        (7,12,'2024-03-15','Good','HyperX Haste 2 สำหรับ LynxClaw'),
        (8,5,'2024-01-25','Excellent','SteelSeries Nova Pro สำหรับ AuroraX'),
        (9,3,'2024-02-20','Good','ASUS 360Hz monitor สำหรับ BlazeKing'),
        (10,8,'2024-03-10','Good','MSI QHD monitor สำหรับ DarkPulse'),
    ])

    # Tournaments (11 rows)
    c.executemany("INSERT INTO tournaments (name,game,prize_pool,start_date,end_date,location,organizer,format,status) VALUES (?,?,?,?,?,?,?,?,?)", [
        ('SEA Championship 2024','CS2',2000000,'2024-03-01','2024-03-15','Bangkok, Thailand','ESL Southeast Asia','Double Elimination','Completed'),
        ('Thailand Open 2024','CS2',500000,'2024-04-10','2024-04-14','Online','TESA','Single Elimination','Completed'),
        ('ROG Masters APAC','Valorant',3000000,'2024-05-20','2024-06-02','Singapore','ASUS ROG','Group Stage + Playoffs','Completed'),
        ('IESF Thailand Qualifier','CS2',200000,'2024-06-15','2024-06-16','Online','IESF','Round Robin','Completed'),
        ('Razer Gold Cup','Valorant',800000,'2024-07-01','2024-07-07','Kuala Lumpur, Malaysia','Razer','Double Elimination','Completed'),
        ('BIG BKK Invitational','CS2',1500000,'2024-08-10','2024-08-18','Bangkok, Thailand','BIG Events','Swiss + Playoffs','Completed'),
        ('SEA Games 2025 Qualifier','Valorant',300000,'2025-01-05','2025-01-06','Online','SEA Games Org','Round Robin','Completed'),
        ('SteelSeries League S3','CS2',600000,'2025-02-01','2025-02-28','Online','SteelSeries','Swiss Format','Ongoing'),
        ('HyperX Showdown 2025','Valorant',1200000,'2025-03-15','2025-03-22','Manila, Philippines','HyperX','Double Elimination','Upcoming'),
        ('IESF World Championship','CS2',10000000,'2025-06-01','2025-06-15','Seoul, South Korea','IESF','Group + Knockout','Upcoming'),
        ('Thailand Pro League S2','CS2',1000000,'2025-04-01','2025-05-31','Online','TESA','Round Robin','Ongoing'),
    ])

    # Match Results (12 rows)
    c.executemany("INSERT INTO match_results (tournament_id,team_id,opponent,score_our,score_opponent,match_date,stage,mvp_player_id,notes) VALUES (?,?,?,?,?,?,?,?,?)", [
        (1,1,'Neon Dragons',2,1,'2024-03-05','Quarter Final',1,'WolfFang ทำ 28 kills'),
        (1,1,'Steel Hawks',2,0,'2024-03-10','Semi Final',2,'WolfFang entry perfect'),
        (1,3,'Thunder Wolves',2,1,'2024-03-14','Grand Final',5,'SharkByte MVP ยิง 32 kills'),
        (2,2,'Cyber Lynx',2,0,'2024-04-11','Round 1',3,'NeonBlade AWP หยุดรัช'),
        (2,2,'Blaze Tigers',1,2,'2024-04-13','Semi Final',7,'BlazeKing สวนกลับสุดเจ๋ง'),
        (3,6,'Aurora Knights',2,1,'2024-05-25','Group Stage',8,'AuroraX clutch หลายจบ'),
        (4,1,'Phantom Squad',2,0,'2024-06-15','Round Robin',1,'ThunderKing IGL ดีเยี่ยม'),
        (5,3,'Crimson Blades',2,1,'2024-07-04','Quarter Final',5,'SharkByte double AWP'),
        (6,7,'Shadow Foxes',2,0,'2024-08-12','Group Stage',10,'BlazeKing dominance'),
        (7,2,'Dark Matter',2,1,'2025-01-05','Round Robin',3,'NeonBlade perfect round'),
        (8,1,'Steel Hawks',1,2,'2025-02-10','Swiss R1',2,'WolfFang top fragger แต่แพ้'),
        (8,4,'Blaze Tigers',2,0,'2025-02-12','Swiss R1',7,'ShadowBolt lurk win games'),
    ])

    conn.commit()
    conn.close()

# ─── ROUTES ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    db = get_db()
    stats = {
        'teams':       db.execute("SELECT COUNT(*) FROM teams").fetchone()[0],
        'players':     db.execute("SELECT COUNT(*) FROM players").fetchone()[0],
        'coaches':     db.execute("SELECT COUNT(*) FROM coaches").fetchone()[0],
        'gear':        db.execute("SELECT COUNT(*) FROM gear").fetchone()[0],
        'tournaments': db.execute("SELECT COUNT(*) FROM tournaments").fetchone()[0],
        'matches':     db.execute("SELECT COUNT(*) FROM match_results").fetchone()[0],
    }
    top_players = db.execute("""
        SELECT p.nickname, p.role, p.rating, t.name AS team_name, t.tag
        FROM players p JOIN teams t ON p.team_id = t.team_id
        ORDER BY p.rating DESC LIMIT 5
    """).fetchall()
    recent_matches = db.execute("""
        SELECT mr.match_date, mr.stage, mr.score_our, mr.score_opponent,
               mr.opponent, t.name AS team_name, t.tag, tn.name AS tournament_name
        FROM match_results mr
        JOIN teams t ON mr.team_id = t.team_id
        JOIN tournaments tn ON mr.tournament_id = tn.tournament_id
        ORDER BY mr.match_date DESC LIMIT 5
    """).fetchall()
    upcoming = db.execute("""
        SELECT name, game, prize_pool, start_date, status
        FROM tournaments WHERE status IN ('Upcoming','Ongoing')
        ORDER BY start_date LIMIT 4
    """).fetchall()
    db.close()
    return render_template('index.html', stats=stats, top_players=top_players,
                           recent_matches=recent_matches, upcoming=upcoming)

# ──── TEAMS ────────────────────────────────────────────────────────────────────
@app.route('/teams')
def teams():
    db = get_db()
    rows = db.execute("""
        SELECT t.*, COUNT(DISTINCT p.player_id) AS player_count,
               COUNT(DISTINCT c.coach_id) AS coach_count
        FROM teams t
        LEFT JOIN players p ON t.team_id = p.team_id
        LEFT JOIN coaches c ON t.team_id = c.team_id
        GROUP BY t.team_id ORDER BY t.win_rate DESC
    """).fetchall()
    db.close()
    return render_template('teams.html', teams=rows)

@app.route('/teams/add', methods=['GET','POST'])
def add_team():
    if request.method == 'POST':
        db = get_db()
        try:
            db.execute("INSERT INTO teams (name,tag,country,founded_year,sponsor,budget,win_rate,description,contact_email,status) VALUES (?,?,?,?,?,?,?,?,?,?)", (
                request.form['name'], request.form['tag'], request.form['country'],
                request.form['founded_year'], request.form['sponsor'],
                request.form['budget'], request.form['win_rate'],
                request.form['description'], request.form['contact_email'], request.form['status']
            ))
            db.commit()
            flash('เพิ่มทีมสำเร็จ!', 'success')
        except sqlite3.IntegrityError:
            flash('ชื่อทีมนี้มีอยู่แล้ว!', 'error')
        finally:
            db.close()
        return redirect(url_for('teams'))
    return render_template('team_form.html', team=None, action='add')

@app.route('/teams/edit/<int:team_id>', methods=['GET','POST'])
def edit_team(team_id):
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute("UPDATE teams SET name=?,tag=?,country=?,founded_year=?,sponsor=?,budget=?,win_rate=?,description=?,contact_email=?,status=? WHERE team_id=?", (
                request.form['name'], request.form['tag'], request.form['country'],
                request.form['founded_year'], request.form['sponsor'],
                request.form['budget'], request.form['win_rate'],
                request.form['description'], request.form['contact_email'],
                request.form['status'], team_id
            ))
            db.commit()
            flash('แก้ไขทีมสำเร็จ!', 'success')
        except sqlite3.IntegrityError:
            flash('ชื่อทีมนี้มีอยู่แล้ว!', 'error')
        finally:
            db.close()
        return redirect(url_for('teams'))
    team = db.execute("SELECT * FROM teams WHERE team_id=?", (team_id,)).fetchone()
    db.close()
    return render_template('team_form.html', team=team, action='edit')

@app.route('/teams/delete/<int:team_id>', methods=['POST'])
def delete_team(team_id):
    db = get_db()
    db.execute("DELETE FROM teams WHERE team_id=?", (team_id,))
    db.commit()
    db.close()
    flash('ลบทีมสำเร็จ!', 'success')
    return redirect(url_for('teams'))

# ──── PLAYERS ─────────────────────────────────────────────────────────────────
@app.route('/players')
def players():
    db = get_db()
    rows = db.execute("""
        SELECT p.*, t.name AS team_name, t.tag
        FROM players p JOIN teams t ON p.team_id = t.team_id
        ORDER BY p.rating DESC
    """).fetchall()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('players.html', players=rows, teams=teams_list)

@app.route('/players/add', methods=['GET','POST'])
def add_player():
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute("INSERT INTO players (team_id,nickname,real_name,role,age,nationality,salary,join_date,rating) VALUES (?,?,?,?,?,?,?,?,?)", (
                request.form['team_id'], request.form['nickname'], request.form['real_name'],
                request.form['role'], request.form['age'], request.form['nationality'],
                request.form['salary'], request.form['join_date'], request.form['rating']
            ))
            db.commit()
            flash('เพิ่มนักแข่งสำเร็จ!', 'success')
        except sqlite3.IntegrityError:
            flash('Nickname นี้มีอยู่แล้ว!', 'error')
        finally:
            db.close()
        return redirect(url_for('players'))
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('player_form.html', player=None, teams=teams_list, action='add')

@app.route('/players/edit/<int:player_id>', methods=['GET','POST'])
def edit_player(player_id):
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute("UPDATE players SET team_id=?,nickname=?,real_name=?,role=?,age=?,nationality=?,salary=?,join_date=?,rating=? WHERE player_id=?", (
                request.form['team_id'], request.form['nickname'], request.form['real_name'],
                request.form['role'], request.form['age'], request.form['nationality'],
                request.form['salary'], request.form['join_date'], request.form['rating'], player_id
            ))
            db.commit()
            flash('แก้ไขนักแข่งสำเร็จ!', 'success')
        except sqlite3.IntegrityError:
            flash('Nickname นี้มีอยู่แล้ว!', 'error')
        finally:
            db.close()
        return redirect(url_for('players'))
    player = db.execute("SELECT * FROM players WHERE player_id=?", (player_id,)).fetchone()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('player_form.html', player=player, teams=teams_list, action='edit')

@app.route('/players/delete/<int:player_id>', methods=['POST'])
def delete_player(player_id):
    db = get_db()
    db.execute("DELETE FROM players WHERE player_id=?", (player_id,))
    db.commit()
    db.close()
    flash('ลบนักแข่งสำเร็จ!', 'success')
    return redirect(url_for('players'))

# ──── COACHES ─────────────────────────────────────────────────────────────────
@app.route('/coaches')
def coaches():
    db = get_db()
    rows = db.execute("""
        SELECT c.*, t.name AS team_name, t.tag
        FROM coaches c JOIN teams t ON c.team_id = t.team_id
        ORDER BY c.experience_years DESC
    """).fetchall()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('coaches.html', coaches=rows, teams=teams_list)

@app.route('/coaches/add', methods=['GET','POST'])
def add_coach():
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO coaches (team_id,name,specialty,nationality,experience_years,salary,join_date,certification,contact_phone) VALUES (?,?,?,?,?,?,?,?,?)", (
            request.form['team_id'], request.form['name'], request.form['specialty'],
            request.form['nationality'], request.form['experience_years'], request.form['salary'],
            request.form['join_date'], request.form['certification'], request.form['contact_phone']
        ))
        db.commit()
        db.close()
        flash('เพิ่มโค้ชสำเร็จ!', 'success')
        return redirect(url_for('coaches'))
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('coach_form.html', coach=None, teams=teams_list, action='add')

@app.route('/coaches/edit/<int:coach_id>', methods=['GET','POST'])
def edit_coach(coach_id):
    db = get_db()
    if request.method == 'POST':
        db.execute("UPDATE coaches SET team_id=?,name=?,specialty=?,nationality=?,experience_years=?,salary=?,join_date=?,certification=?,contact_phone=? WHERE coach_id=?", (
            request.form['team_id'], request.form['name'], request.form['specialty'],
            request.form['nationality'], request.form['experience_years'], request.form['salary'],
            request.form['join_date'], request.form['certification'], request.form['contact_phone'], coach_id
        ))
        db.commit()
        db.close()
        flash('แก้ไขโค้ชสำเร็จ!', 'success')
        return redirect(url_for('coaches'))
    coach = db.execute("SELECT * FROM coaches WHERE coach_id=?", (coach_id,)).fetchone()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    db.close()
    return render_template('coach_form.html', coach=coach, teams=teams_list, action='edit')

@app.route('/coaches/delete/<int:coach_id>', methods=['POST'])
def delete_coach(coach_id):
    db = get_db()
    db.execute("DELETE FROM coaches WHERE coach_id=?", (coach_id,))
    db.commit()
    db.close()
    flash('ลบโค้ชสำเร็จ!', 'success')
    return redirect(url_for('coaches'))

# ──── GEAR ────────────────────────────────────────────────────────────────────
@app.route('/gear')
def gear():
    db = get_db()
    rows = db.execute("SELECT * FROM gear ORDER BY type, brand").fetchall()
    db.close()
    return render_template('gear.html', gear_list=rows)

@app.route('/gear/add', methods=['GET','POST'])
def add_gear():
    if request.method == 'POST':
        db = get_db()
        db.execute("INSERT INTO gear (brand,model,type,price,stock,description,warranty_months,purchased_date,supplier) VALUES (?,?,?,?,?,?,?,?,?)", (
            request.form['brand'], request.form['model'], request.form['type'],
            request.form['price'], request.form['stock'], request.form['description'],
            request.form['warranty_months'], request.form['purchased_date'], request.form['supplier']
        ))
        db.commit()
        db.close()
        flash('เพิ่มอุปกรณ์สำเร็จ!', 'success')
        return redirect(url_for('gear'))
    return render_template('gear_form.html', item=None, action='add')

@app.route('/gear/edit/<int:gear_id>', methods=['GET','POST'])
def edit_gear(gear_id):
    db = get_db()
    if request.method == 'POST':
        db.execute("UPDATE gear SET brand=?,model=?,type=?,price=?,stock=?,description=?,warranty_months=?,purchased_date=?,supplier=? WHERE gear_id=?", (
            request.form['brand'], request.form['model'], request.form['type'],
            request.form['price'], request.form['stock'], request.form['description'],
            request.form['warranty_months'], request.form['purchased_date'],
            request.form['supplier'], gear_id
        ))
        db.commit()
        db.close()
        flash('แก้ไขอุปกรณ์สำเร็จ!', 'success')
        return redirect(url_for('gear'))
    item = db.execute("SELECT * FROM gear WHERE gear_id=?", (gear_id,)).fetchone()
    db.close()
    return render_template('gear_form.html', item=item, action='edit')

@app.route('/gear/delete/<int:gear_id>', methods=['POST'])
def delete_gear(gear_id):
    db = get_db()
    db.execute("DELETE FROM gear WHERE gear_id=?", (gear_id,))
    db.commit()
    db.close()
    flash('ลบอุปกรณ์สำเร็จ!', 'success')
    return redirect(url_for('gear'))

# ──── PLAYER GEAR ─────────────────────────────────────────────────────────────
@app.route('/player-gear')
def player_gear():
    db = get_db()
    rows = db.execute("""
        SELECT pg.*, p.nickname, g.brand, g.model, g.type, t.tag
        FROM player_gear pg
        JOIN players p ON pg.player_id = p.player_id
        JOIN gear g    ON pg.gear_id   = g.gear_id
        JOIN teams t   ON p.team_id    = t.team_id
        ORDER BY pg.assigned_date DESC
    """).fetchall()
    players_list = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    gear_list    = db.execute("SELECT gear_id, brand, model FROM gear ORDER BY brand").fetchall()
    db.close()
    return render_template('player_gear.html', assignments=rows,
                           players=players_list, gear_list=gear_list)

@app.route('/player-gear/add', methods=['GET','POST'])
def add_player_gear():
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO player_gear (player_id,gear_id,assigned_date,condition,notes) VALUES (?,?,?,?,?)", (
            request.form['player_id'], request.form['gear_id'],
            request.form['assigned_date'], request.form['condition'], request.form['notes']
        ))
        db.commit()
        db.close()
        flash('จ่ายอุปกรณ์สำเร็จ!', 'success')
        return redirect(url_for('player_gear'))
    players_list = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    gear_list    = db.execute("SELECT gear_id, brand, model FROM gear ORDER BY brand").fetchall()
    db.close()
    return render_template('player_gear_form.html', item=None,
                           players=players_list, gear_list=gear_list, action='add')

@app.route('/player-gear/edit/<int:assignment_id>', methods=['GET','POST'])
def edit_player_gear(assignment_id):
    db = get_db()
    if request.method == 'POST':
        db.execute("UPDATE player_gear SET player_id=?,gear_id=?,assigned_date=?,condition=?,notes=? WHERE assignment_id=?", (
            request.form['player_id'], request.form['gear_id'],
            request.form['assigned_date'], request.form['condition'],
            request.form['notes'], assignment_id
        ))
        db.commit()
        db.close()
        flash('แก้ไขการจ่ายอุปกรณ์สำเร็จ!', 'success')
        return redirect(url_for('player_gear'))
    item         = db.execute("SELECT * FROM player_gear WHERE assignment_id=?", (assignment_id,)).fetchone()
    players_list = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    gear_list    = db.execute("SELECT gear_id, brand, model FROM gear ORDER BY brand").fetchall()
    db.close()
    return render_template('player_gear_form.html', item=item,
                           players=players_list, gear_list=gear_list, action='edit')

@app.route('/player-gear/delete/<int:assignment_id>', methods=['POST'])
def delete_player_gear(assignment_id):
    db = get_db()
    db.execute("DELETE FROM player_gear WHERE assignment_id=?", (assignment_id,))
    db.commit()
    db.close()
    flash('ลบการจ่ายอุปกรณ์สำเร็จ!', 'success')
    return redirect(url_for('player_gear'))

# ──── TOURNAMENTS ─────────────────────────────────────────────────────────────
@app.route('/tournaments')
def tournaments():
    db = get_db()
    rows = db.execute("SELECT * FROM tournaments ORDER BY start_date DESC").fetchall()
    db.close()
    return render_template('tournaments.html', tournaments=rows)

@app.route('/tournaments/add', methods=['GET','POST'])
def add_tournament():
    if request.method == 'POST':
        db = get_db()
        db.execute("INSERT INTO tournaments (name,game,prize_pool,start_date,end_date,location,organizer,format,status) VALUES (?,?,?,?,?,?,?,?,?)", (
            request.form['name'], request.form['game'], request.form['prize_pool'],
            request.form['start_date'], request.form['end_date'], request.form['location'],
            request.form['organizer'], request.form['format'], request.form['status']
        ))
        db.commit()
        db.close()
        flash('เพิ่มรายการแข่งสำเร็จ!', 'success')
        return redirect(url_for('tournaments'))
    return render_template('tournament_form.html', t=None, action='add')

@app.route('/tournaments/edit/<int:t_id>', methods=['GET','POST'])
def edit_tournament(t_id):
    db = get_db()
    if request.method == 'POST':
        db.execute("UPDATE tournaments SET name=?,game=?,prize_pool=?,start_date=?,end_date=?,location=?,organizer=?,format=?,status=? WHERE tournament_id=?", (
            request.form['name'], request.form['game'], request.form['prize_pool'],
            request.form['start_date'], request.form['end_date'], request.form['location'],
            request.form['organizer'], request.form['format'], request.form['status'], t_id
        ))
        db.commit()
        db.close()
        flash('แก้ไขรายการแข่งสำเร็จ!', 'success')
        return redirect(url_for('tournaments'))
    t = db.execute("SELECT * FROM tournaments WHERE tournament_id=?", (t_id,)).fetchone()
    db.close()
    return render_template('tournament_form.html', t=t, action='edit')

@app.route('/tournaments/delete/<int:t_id>', methods=['POST'])
def delete_tournament(t_id):
    db = get_db()
    db.execute("DELETE FROM tournaments WHERE tournament_id=?", (t_id,))
    db.commit()
    db.close()
    flash('ลบรายการแข่งสำเร็จ!', 'success')
    return redirect(url_for('tournaments'))

# ──── MATCH RESULTS ───────────────────────────────────────────────────────────
@app.route('/results')
def results():
    db = get_db()
    rows = db.execute("""
        SELECT mr.*, t.name AS team_name, t.tag,
               tn.name AS tournament_name,
               p.nickname AS mvp_nickname
        FROM match_results mr
        JOIN teams t       ON mr.team_id       = t.team_id
        JOIN tournaments tn ON mr.tournament_id = tn.tournament_id
        LEFT JOIN players p ON mr.mvp_player_id = p.player_id
        ORDER BY mr.match_date DESC
    """).fetchall()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    t_list     = db.execute("SELECT tournament_id, name FROM tournaments ORDER BY name").fetchall()
    p_list     = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    db.close()
    return render_template('results.html', results=rows,
                           teams=teams_list, tournaments=t_list, players=p_list)

@app.route('/results/add', methods=['GET','POST'])
def add_result():
    db = get_db()
    if request.method == 'POST':
        mvp = request.form['mvp_player_id'] or None
        db.execute("INSERT INTO match_results (tournament_id,team_id,opponent,score_our,score_opponent,match_date,stage,mvp_player_id,notes) VALUES (?,?,?,?,?,?,?,?,?)", (
            request.form['tournament_id'], request.form['team_id'], request.form['opponent'],
            request.form['score_our'], request.form['score_opponent'], request.form['match_date'],
            request.form['stage'], mvp, request.form['notes']
        ))
        db.commit()
        db.close()
        flash('เพิ่มผลการแข่งสำเร็จ!', 'success')
        return redirect(url_for('results'))
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    t_list     = db.execute("SELECT tournament_id, name FROM tournaments ORDER BY name").fetchall()
    p_list     = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    db.close()
    return render_template('result_form.html', r=None,
                           teams=teams_list, tournaments=t_list, players=p_list, action='add')

@app.route('/results/edit/<int:r_id>', methods=['GET','POST'])
def edit_result(r_id):
    db = get_db()
    if request.method == 'POST':
        mvp = request.form['mvp_player_id'] or None
        db.execute("UPDATE match_results SET tournament_id=?,team_id=?,opponent=?,score_our=?,score_opponent=?,match_date=?,stage=?,mvp_player_id=?,notes=? WHERE result_id=?", (
            request.form['tournament_id'], request.form['team_id'], request.form['opponent'],
            request.form['score_our'], request.form['score_opponent'], request.form['match_date'],
            request.form['stage'], mvp, request.form['notes'], r_id
        ))
        db.commit()
        db.close()
        flash('แก้ไขผลการแข่งสำเร็จ!', 'success')
        return redirect(url_for('results'))
    r          = db.execute("SELECT * FROM match_results WHERE result_id=?", (r_id,)).fetchone()
    teams_list = db.execute("SELECT team_id, name FROM teams ORDER BY name").fetchall()
    t_list     = db.execute("SELECT tournament_id, name FROM tournaments ORDER BY name").fetchall()
    p_list     = db.execute("SELECT player_id, nickname FROM players ORDER BY nickname").fetchall()
    db.close()
    return render_template('result_form.html', r=r,
                           teams=teams_list, tournaments=t_list, players=p_list, action='edit')

@app.route('/results/delete/<int:r_id>', methods=['POST'])
def delete_result(r_id):
    db = get_db()
    db.execute("DELETE FROM match_results WHERE result_id=?", (r_id,))
    db.commit()
    db.close()
    flash('ลบผลการแข่งสำเร็จ!', 'success')
    return redirect(url_for('results'))

# ─── MAIN ──────────────────────────────────────────────────────────────────────
# init_db ถูกเรียกตอน module โหลด เพื่อรองรับ WSGI (PythonAnywhere) ด้วย
with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True)

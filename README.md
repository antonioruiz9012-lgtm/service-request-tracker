# Service request tracker demo

A maintenance team needs to see which jobs are still open and send a list of completed work. In this synthetic demo, closing one request brought the closed list to two. The CSV matched both visible records exactly and excluded all three unfinished jobs.

[Desktop](board-1280.png) and [mobile](board-390.png) show the actual Spanish interface after the update. [Test output](test-results.txt) records two independent runs.

## Run locally

Use a disposable local MySQL 8 or MariaDB server, PHP 8.2+ with pdo_mysql and mbstring, and a writable PHP session directory. Run from tracker in Bash. Only serve public/. This single-user demo has no login or access roles. Keep it on loopback and use fictional data.

In a local admin SQL session (mysql -u root -p or mariadb), replace the password placeholder with a unique local password and run once on a fresh instance.

    CREATE DATABASE tracker_demo CHARACTER SET utf8mb4;
    CREATE USER 'tracker'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_LOCAL_PASSWORD';
    GRANT SELECT,INSERT,UPDATE ON tracker_demo.* TO 'tracker'@'127.0.0.1';

Load the files as admin. Substitute mariadb for mysql if needed.

    mysql --default-character-set=utf8mb4 -u root -p tracker_demo < schema.sql
    mysql --default-character-set=utf8mb4 -u root -p tracker_demo < seed.sql
    export TRACK_DSN='mysql:host=127.0.0.1;port=3306;dbname=tracker_demo;charset=utf8mb4'
    export TRACK_USER=tracker
    read -rsp "Local tracker password " TRACK_PASS
    export TRACK_PASS
    php -r 'require "db.php"; echo connectDB()->query("SELECT VERSION()")->fetchColumn(),PHP_EOL;'
    php -S 127.0.0.1:8080 -t public

Open http://127.0.0.1:8080/ and enter a title and zone. Choose a status and click Guardar. Apply filters with Filtrar before downloading CSV. Stop with Ctrl+C.

## Repeat the checks

In a second terminal in tracker, choose one test per fresh four-row database. Each adds two rows. The HTTP test uses Python 3.10+ and its standard library.

    python3 http_test.py

For the browser test use a fresh seed instead. It refreshes the screenshots. Set CHROMIUM_BIN to an existing Chromium executable or install Playwright Chromium as shown.

    python3 -m venv .venv
    .venv/bin/python -m pip install playwright
    .venv/bin/python -m playwright install chromium
    .venv/bin/python smoke.py

Both passed on PHP 8.4.27 with PDO MySQL and MariaDB 11.8.9 on local port 33865. The tests created Revisión, zona "Niño", closed it, reloaded, and matched the filtered CSV to IDs 5 and 2. Chromium showed no horizontal overflow at 390 and 1280 pixels. The server rejected whitespace-only titles and invalid states with 422 and a bad CSRF token with 403. The row count stayed at four after those attempts.

The app binds query parameters, escapes HTML and prefixes formula-like CSV cells with an apostrophe. Import untrusted text as text. The tests parsed CSV with Python and checked a formula prefix and literal HTML. Oracle MySQL and desktop Excel remain untested.

## Customer brief

**EN** I build a shared service log so teams can update requests by area and export just the jobs they have finished.

**ES** Desarrollo un registro de servicio para que tu equipo actualice solicitudes por zona y exporte solo los trabajos terminados.

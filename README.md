# Service request tracker

A maintenance team needs to separate finished jobs from work still in progress. In this Spanish-language demo, closing a new request leaves two closed records. The desktop and mobile CSV downloads contain the same two jobs and exclude all three unfinished ones.

![Two closed service requests](closed-desktop.png)

[Mobile filter](closed-mobile.png) · [Downloaded CSV](closed.csv) · [Test log](test-results.txt) · [All requests](board-1280.png)

## Start locally

Use a fresh disposable MySQL 8 instance, its command-line client, PHP 8.2+ with pdo_mysql, mbstring and writable session storage. Run commands from this directory. This single-user demo has no authentication. Use synthetic data and bind only to loopback. GitHub Pages cannot run PHP.

Start a local admin session with the following command.

    mysql --default-character-set=utf8mb4 -u root -p

In that client, replace the password placeholder with a unique local password. Run these commands once.

    CREATE DATABASE tracker_demo CHARACTER SET utf8mb4;
    CREATE USER 'tracker'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_LOCAL_PASSWORD';
    GRANT SELECT, INSERT, UPDATE ON tracker_demo.* TO 'tracker'@'127.0.0.1';
    USE tracker_demo;
    SOURCE schema.sql
    SOURCE seed.sql
    exit

In PowerShell, start the application with the same local password. Adjust port 3306 if needed.

    $env:TRACK_DSN = 'mysql:host=127.0.0.1;port=3306;dbname=tracker_demo;charset=utf8mb4'
    $env:TRACK_USER = 'tracker'
    $env:TRACK_PASS = (Get-Credential -UserName tracker -Message 'Local database password').GetNetworkCredential().Password
    php engine.php
    php -S 127.0.0.1:8080 -t public

In Bash, use these commands instead.

    export TRACK_DSN='mysql:host=127.0.0.1;port=3306;dbname=tracker_demo;charset=utf8mb4'
    export TRACK_USER=tracker
    read -rsp "Local tracker password " TRACK_PASS
    export TRACK_PASS
    php engine.php
    php -S 127.0.0.1:8080 -t public

Open http://127.0.0.1:8080/ and enter a title and zone. Choose a status and click Guardar. Apply filters with Filtrar before downloading CSV. Stop with Ctrl+C and close the terminal to clear the session environment.

## Verification

Each test needs a separate fresh database with just the four seed records. Run one test before making manual changes. Each adds two records. Use a second terminal in this directory with Python 3.10+.

For the HTTP test, run the following.

    python http_test.py

For the browser test, use a new seeded instance. This test refreshes the screenshots and closed.csv. Set CHROMIUM_BIN to use an existing Chromium executable or install Playwright Chromium.

    python -m pip install playwright
    python -m playwright install chromium
    python smoke.py

The tests ran on Linux with PHP 8.4.27 and MySQL Community Server 8.4.13 on loopback port 33865. The diagnostic in engine.php uses the same PDO connection as the application. The test harness initialized the tables through PDO. Windows setup and desktop Excel were not tested.

The browser created Revisión, zona "Niño", closed it and reloaded. IDs 5 and 2 matched the downloaded CSV in all four fields. Filtering closed jobs by Niño returned only ID 5. Filtering them by Taller returned no records. Chromium used a 1280-pixel desktop and a 390 × 844 touch emulation. The mobile test tapped the filter and download buttons and compared the downloaded bytes with the desktop CSV.

Server checks rejected empty and whitespace-only titles and invalid states with HTTP 422 and an incorrect CSRF token with 403. The count stayed at four after these attempts. The application binds query parameters, escapes HTML and prefixes formula-like CSV cells with an apostrophe. Tests checked literal HTML and a formula prefix. Import untrusted data as text.

## Customer brief

**EN** I build service logs that let teams update requests by area and export only completed work.

**ES** Desarrollo registros de servicio para actualizar solicitudes por zona y exportar solo los trabajos terminados.

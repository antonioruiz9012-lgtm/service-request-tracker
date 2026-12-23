<?php
function connectDB(): PDO {
    return new PDO(getenv('TRACK_DSN'),getenv('TRACK_USER'),getenv('TRACK_PASS'),[
        PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_EMULATE_PREPARES=>false,
        PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC
    ]);
}

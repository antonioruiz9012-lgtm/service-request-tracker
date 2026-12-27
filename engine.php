<?php
// CLI diagnostic outside the public document root.
require __DIR__.'/db.php';
echo 'PHP ', PHP_VERSION, PHP_EOL;
print_r(connectDB()->query('SELECT VERSION(), @@version_comment, DATABASE()')->fetch());

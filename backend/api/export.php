<?php
error_reporting(0);
require_once 'config.php';

$stmt = $pdo->query("SELECT * FROM records");
$records = $stmt->fetchAll();

header('Content-Type: text/csv');
header('Content-Disposition: attachment; filename=time_records.csv');

$h = fopen('php://output', 'w');
fputcsv($h, ['date', 'activity', 'duration', 'description']);
foreach ($records as $r) {
    fputcsv($h, [$r['created_at'], $r['activity'], $r['duration'], $r['description']]);
}
fclose($h);
exit;
?>
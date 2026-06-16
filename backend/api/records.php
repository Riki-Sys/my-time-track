<?php
require_once '../config.php';

$method = $_SERVER['REQUEST_METHOD'];

// GET 获取记录列表
if ($method === 'GET') {
    $stmt = $pdo->query("SELECT * FROM records ORDER BY created_at DESC");
    echo json_encode($stmt->fetchAll(PDO::FETCH_ASSOC));
}

// POST 创建记录
if ($method === 'POST') {
    $data = json_decode(file_get_contents('php://input'), true);
    $stmt = $pdo->prepare("INSERT INTO records (user_id, activity, duration, description) VALUES (1, ?, ?, ?)");
    $stmt->execute([$data['activity'], $data['duration'], $data['description']]);
    echo json_encode(['id' => $pdo->lastInsertId(), 'success' => true]);
}
?>
<?php
require_once '../config.php';
$method = $_SERVER['REQUEST_METHOD'];

// GET请求：获取标签列表
if ($method === 'GET') {
    $stmt = $pdo->query("SELECT * FROM tags ORDER BY id DESC");
    echo json_encode($stmt->fetchAll(PDO::FETCH_ASSOC));
}

// POST请求：创建新标签
if ($method === 'POST') {
    $data = json_decode(file_get_contents('php://input'), true);
    $stmt = $pdo->prepare("INSERT INTO tags (user_id, name, color) VALUES (1, ?, ?)");
    $stmt->execute([$data['name'], $data['color'] ?? '#3b82f6']);
    echo json_encode(['success' => true, 'id' => $pdo->lastInsertId()]);
}

// DELETE请求：删除标签
if ($method === 'DELETE') {
    $id = $_GET['id'];
    $stmt = $pdo->prepare("DELETE FROM tags WHERE id = ?");
    $stmt->execute([$id]);
    echo json_encode(['success' => true]);
}
?>
-- ============================================
-- 企业应用实训-时间追踪系统 建表SQL
-- 执行顺序：按顺序从上到下执行
-- ============================================

-- 1. 创建用户表（基础表）
CREATE TABLE IF NOT EXISTS `users` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `name` varchar(50) NOT NULL COMMENT '用户名',
  `email` varchar(100) NOT NULL COMMENT '邮箱',
  `password` varchar(255) NOT NULL COMMENT '密码',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 2. 创建时间记录表（基础表）
CREATE TABLE IF NOT EXISTS `records` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '记录ID',
  `user_id` bigint(20) NOT NULL COMMENT '用户ID',
  `activity` varchar(100) NOT NULL COMMENT '活动名称',
  `duration` int(11) NOT NULL COMMENT '时长（分钟）',
  `description` text COMMENT '描述',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='时间记录表';

-- 3. 创建标签表（新增功能表）
CREATE TABLE IF NOT EXISTS `tags` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '标签ID',
  `user_id` bigint(20) NOT NULL COMMENT '用户ID',
  `name` varchar(50) NOT NULL COMMENT '标签名称',
  `color` varchar(20) DEFAULT '#3b82f6' COMMENT '标签颜色',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='标签表';

-- 4. 创建记录-标签关联表（多对多中间表）
CREATE TABLE IF NOT EXISTS `record_tag` (
  `record_id` bigint(20) NOT NULL COMMENT '记录ID',
  `tag_id` bigint(20) NOT NULL COMMENT '标签ID',
  PRIMARY KEY (`record_id`,`tag_id`),
  KEY `tag_id` (`tag_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='记录标签关联表';

-- ============================================
-- 插入测试数据
-- ============================================

-- 插入测试用户
INSERT INTO `users` (`name`, `email`, `password`) VALUES
('测试用户', 'test@example.com', '123456');

-- 插入测试时间记录
INSERT INTO `records` (`user_id`, `activity`, `duration`, `description`) VALUES
(1, '学习PHP', 120, '企业应用实训项目开发'),
(1, '写报告', 60, '整理实训报告'),
(1, '前端开发', 90, 'Vue组件开发'),
(1, '数据库设计', 45, '设计表结构');

-- 插入测试标签
INSERT INTO `tags` (`user_id`, `name`, `color`) VALUES
(1, '学习', '#3b82f6'),
(1, '工作', '#10b981'),
(1, '娱乐', '#f59e0b'),
(1, '运动', '#ef4444');

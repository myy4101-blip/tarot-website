-- ============================================================
-- 塔罗牌占卜网站 · MySQL 建表脚本
-- 版本: Django 4.2 migrations 导出
-- 使用: mysql -u root -p < create_tables.sql
-- ============================================================

-- 如果存在同名数据库，先删除（谨慎！）
-- DROP DATABASE IF EXISTS tarot_letos;

CREATE DATABASE IF NOT EXISTS tarot_letos
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE tarot_letos;

-- ============================================================
-- 用户表 (继承 Django auth_user)
-- Django 自动创建 auth_user + 我们的扩展字段
-- ============================================================

-- user: 自定义用户模型
CREATE TABLE IF NOT EXISTS `user` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `nickname` varchar(30) NOT NULL DEFAULT '',
  `avatar` varchar(500) NOT NULL DEFAULT '',
  `bio` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `user_created_at_9c4b6e4b_idx` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Django 内置表（由 migrate 自动创建，这里列出说明）
-- auth_group / auth_permission / auth_user_groups / auth_user_user_permissions
-- django_session / django_admin_log / django_content_type

-- ============================================================
-- tarot_card: 78 张塔罗牌
-- ============================================================
CREATE TABLE IF NOT EXISTS `tarot_card` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `number` int(11) NOT NULL COMMENT '唯一编号 0-77',
  `card_id` varchar(10) NOT NULL COMMENT '原始ID m0/wA/cQn...',
  `rank` varchar(8) NOT NULL COMMENT '罗马数字/等级',
  `category` varchar(10) NOT NULL COMMENT 'major/minor',
  `suit` varchar(12) NOT NULL DEFAULT '' COMMENT 'wands/cups/swords/pentacles',
  `suit_cn` varchar(10) NOT NULL DEFAULT '',
  `element` varchar(4) NOT NULL DEFAULT '' COMMENT '火/水/风/土',
  `name_cn` varchar(30) NOT NULL,
  `name_en` varchar(50) NOT NULL,
  `upright_meaning` longtext NOT NULL,
  `reversed_meaning` longtext NOT NULL,
  `keywords` longtext NOT NULL COMMENT 'JSON 数组',
  `yi` varchar(100) NOT NULL DEFAULT '',
  `ji` varchar(100) NOT NULL DEFAULT '',
  `image_path` varchar(200) NOT NULL DEFAULT '',
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_tarot_card_number` (`number`),
  UNIQUE KEY `card_id` (`card_id`),
  KEY `idx_tarot_category` (`category`),
  KEY `idx_tarot_suit` (`suit`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- reading: 占卜记录
-- ============================================================
CREATE TABLE IF NOT EXISTS `reading` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `theme` varchar(15) NOT NULL,
  `spread` varchar(30) NOT NULL,
  `question` longtext NOT NULL,
  `position` varchar(15) NOT NULL DEFAULT '',
  `is_reversed` tinyint(1) NOT NULL,
  `interpretation` longtext NOT NULL,
  `batch_id` varchar(36) NOT NULL COMMENT '同一次占卜的UUID',
  `final_text` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `card_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_reading_user_time` (`user_id`, `created_at`),
  KEY `idx_reading_batch` (`batch_id`),
  CONSTRAINT `reading_card_id_fk`
    FOREIGN KEY (`card_id`) REFERENCES `tarot_card` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `reading_user_id_fk`
    FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- daily_fortune: 每日运势
--   用户+日期 唯一约束
-- ============================================================
CREATE TABLE IF NOT EXISTS `daily_fortune` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `is_reversed` tinyint(1) NOT NULL,
  `yi_list` longtext NOT NULL COMMENT 'JSON 数组',
  `ji_list` longtext NOT NULL COMMENT 'JSON 数组',
  `created_at` datetime(6) NOT NULL,
  `card_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_daily_fortune_user_date` (`user_id`, `date`),
  KEY `idx_daily_user_date` (`user_id`, `date`),
  CONSTRAINT `daily_fortune_card_id_fk`
    FOREIGN KEY (`card_id`) REFERENCES `tarot_card` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `daily_fortune_user_id_fk`
    FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 数据初始化（用 management command 更方便跨平台）
--   python manage.py import_cards      # 导入 78 张牌
--   python manage.py createsuperuser   # 创建管理员
-- ============================================================

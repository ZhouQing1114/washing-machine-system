-- =====================================================================
-- 宿舍共享洗衣机状态监测与排队系统 —— 数据库结构脚本
-- 归属：组员1（后端·设备域）
--
-- 说明：这个脚本只建「设备域」的两张表。
--       用户/排队/报修相关的表由组员2 负责，不要混在这个文件里，
--       否则两个人同时改库会互相覆盖。
-- 执行方式：mysql -uroot -p < schema.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `washer`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE `washer`;

-- ---------------------------------------------------------------------
-- 1) device：设备表，一台洗衣机一行，是设备域的主数据
--    MQTT 报文里的 deviceNo 就是这里的 device_no
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `device`;
CREATE TABLE `device`
(
    `id`              BIGINT      NOT NULL AUTO_INCREMENT COMMENT '主键',
    `device_no`       VARCHAR(32) NOT NULL COMMENT '设备编号（MQTT 主题用），如 WASH-A101-01',
    `name`            VARCHAR(64) NOT NULL DEFAULT '' COMMENT '显示名，如 A栋101-1号机',
    `building`        VARCHAR(32) NOT NULL DEFAULT '' COMMENT '楼栋',
    `room`            VARCHAR(32) NOT NULL DEFAULT '' COMMENT '楼层/房间',
    `location`        VARCHAR(64) NOT NULL DEFAULT '' COMMENT '位置描述',
    `brand`           VARCHAR(32) NOT NULL DEFAULT '' COMMENT '品牌',
    `online_status`   TINYINT     NOT NULL DEFAULT 0 COMMENT '在线状态 0离线 1在线',
    `run_state`       TINYINT     NOT NULL DEFAULT 0 COMMENT '运行状态 0空闲 1洗涤 2脱水 3结束待取件 4故障',
    `fault_code`      VARCHAR(32) NOT NULL DEFAULT '' COMMENT '故障码，空串表示无故障',
    `remaining_sec`   INT         NOT NULL DEFAULT 0 COMMENT '预计剩余秒数，0 表示未知',
    `current_user_no` VARCHAR(32) NOT NULL DEFAULT '' COMMENT '当前使用人学号，空串表示无人使用',
    `firmware_ver`    VARCHAR(32) NOT NULL DEFAULT '' COMMENT '固件版本号',
    `last_heartbeat`  DATETIME    NULL COMMENT '最后一次心跳时间',
    `last_report`     DATETIME    NULL COMMENT '最后一次数据上报时间',
    `deleted`         TINYINT     NOT NULL DEFAULT 0 COMMENT '逻辑删除 0正常 1已删除',
    `created_at`      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at`      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_device_no` (`device_no`),
    KEY `idx_building_room` (`building`, `room`),
    KEY `idx_run_state` (`run_state`),
    KEY `idx_online` (`online_status`)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='洗衣机设备表';

-- ---------------------------------------------------------------------
-- 2) device_status_log：时序表，每次设备上报一条
--    这是「历史回放 / 使用率统计 / 剩余时长预测」的数据底座，
--    所以字段只增不减，别在这里做业务判断。
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS `device_status_log`;
CREATE TABLE `device_status_log`
(
    `id`           BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    `device_no`    VARCHAR(32)   NOT NULL COMMENT '设备编号',
    `run_state`    TINYINT       NOT NULL DEFAULT 0 COMMENT '上报时运行状态',
    `current_a`    DECIMAL(6, 3) NOT NULL DEFAULT 0.000 COMMENT '采样电流（安培）',
    `power_w`      DECIMAL(8, 2) NOT NULL DEFAULT 0.00 COMMENT '功率（瓦）',
    `remaining_sec` INT          NOT NULL DEFAULT 0 COMMENT '预估剩余秒数',
    `report_time`  DATETIME(3)   NOT NULL COMMENT '设备上报时间（毫秒精度）',
    `created_at`   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    PRIMARY KEY (`id`),
    KEY `idx_device_time` (`device_no`, `report_time`),
    KEY `idx_report_time` (`report_time`)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='设备上报时序表';

-- ---------------------------------------------------------------------
-- 3) 本地联调用的示例数据（只在本机开发时用，线上/演示环境删掉即可）
-- ---------------------------------------------------------------------
INSERT INTO `device` (`device_no`, `name`, `building`, `room`, `location`, `brand`)
VALUES ('WASH-A101-01', 'A栋101-1号机', 'A栋', '101', '洗漱间左侧', '海尔'),
       ('WASH-A101-02', 'A栋101-2号机', 'A栋', '101', '洗漱间右侧', '海尔'),
       ('WASH-B203-01', 'B栋203-1号机', 'B栋', '203', '阳台边', '小天鹅'),
       ('WASH-B203-02', 'B栋203-2号机', 'B栋', '203', '阳台边', '小天鹅'),
       ('WASH-C305-01', 'C栋305-1号机', 'C栋', '305', '洗衣房入口', '美的'),
       ('WASH-C305-02', 'C栋305-2号机', 'C栋', '305', '洗衣房里侧', '美的');

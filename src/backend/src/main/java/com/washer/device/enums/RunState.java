package com.washer.device.enums;

import lombok.Getter;

/**
 * 运行状态枚举。数据库里存的是数字（0~4），
 * 代码里用枚举，避免到处写魔法数字 0/1/2。
 */
@Getter
public enum RunState {

    IDLE(0, "空闲"),
    WASHING(1, "洗涤"),
    SPINNING(2, "脱水"),
    FINISHED(3, "结束待取件"),
    FAULT(4, "故障");

    private final int code;
    private final String desc;

    RunState(int code, String desc) {
        this.code = code;
        this.desc = desc;
    }

    public static RunState of(Integer code) {
        if (code == null) {
            return IDLE;
        }
        for (RunState s : values()) {
            if (s.code == code) {
                return s;
            }
        }
        return IDLE;
    }
}

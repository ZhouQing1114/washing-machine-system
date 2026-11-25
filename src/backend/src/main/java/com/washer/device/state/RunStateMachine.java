package com.washer.device.state;

import com.washer.device.enums.RunState;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/**
 * 运行状态机：规定哪些状态之间可以跳转。
 *
 * 为什么需要它？
 * 设备上报的是「它自己认为的状态」，现实里会出现：
 *   - 断电重启后直接报「空闲」，但上一轮其实在洗涤；
 *   - 电流抖动导致一秒钟内 空闲→洗涤→空闲 反复跳；
 *   - 坏固件报出 「空闲 → 结束待取件」 这种物理上不可能的跳转。
 * 如果不校验，数据库状态就会变成一堆自相矛盾的记录，后面排队、预测全部失效。
 *
 * 设计原则：非法跳转**不修改设备状态**，但仍然把原始数据写进时序表，
 * 这样既有干净的状态，又保留了原始证据可以追溯。
 */
public final class RunStateMachine {

    /** 合法跳转白名单：key 是当前状态，value 是允许到达的状态 */
    private static final Map<RunState, Set<RunState>> ALLOWED = Map.of(
            // 空闲：可以开始洗，可以直接故障
            RunState.IDLE, EnumSet.of(RunState.WASHING, RunState.FAULT),
            // 洗涤：进入脱水、洗完、中途取消回空闲、故障
            RunState.WASHING, EnumSet.of(RunState.SPINNING, RunState.FINISHED, RunState.IDLE, RunState.FAULT),
            // 脱水：可能再洗一轮（漂洗）、洗完、取消回空闲、故障
            RunState.SPINNING, EnumSet.of(RunState.WASHING, RunState.FINISHED, RunState.IDLE, RunState.FAULT),
            // 结束待取件：被取走回到空闲、故障
            RunState.FINISHED, EnumSet.of(RunState.IDLE, RunState.FAULT),
            // 故障：修好后回空闲或直接开始洗
            RunState.FAULT, EnumSet.of(RunState.IDLE, RunState.WASHING)
    );

    private RunStateMachine() {
    }

    /**
     * 判断能否从 from 跳到 to。
     * 状态码非法（不在 0~4）或跳转不在白名单里都返回 false。
     */
    public static boolean canTransit(Integer fromCode, Integer toCode) {
        if (!isValidCode(fromCode) || !isValidCode(toCode)) {
            return false;
        }
        RunState from = RunState.of(fromCode);
        RunState to = RunState.of(toCode);
        // 状态没变是允许的（重复上报同一状态很常见）
        if (from == to) {
            return true;
        }
        Set<RunState> targets = ALLOWED.get(from);
        return targets != null && targets.contains(to);
    }

    /** 非法跳转时生成可读的错误信息，便于日志和排查 */
    public static String rejectMessage(Integer fromCode, Integer toCode) {
        return "非法状态跳转：" + RunState.of(fromCode).getDesc() + " → " + RunState.of(toCode).getDesc();
    }

    /**
     * 状态码必须是 0~4 的合法值。
     * 这一步很重要：RunState.of() 对未知值会兜底成「空闲」，
     * 如果不先校验，设备发个 99 进来就会被当成「空闲 → 空闲」而放行。
     */
    private static boolean isValidCode(Integer code) {
        return code != null && code >= 0 && code <= 4;
    }
}

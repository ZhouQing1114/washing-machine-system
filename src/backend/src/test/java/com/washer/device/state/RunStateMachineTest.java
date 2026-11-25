package com.washer.device.state;

import com.washer.device.enums.RunState;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 状态机单元测试：只测纯函数，不碰数据库，跑起来毫秒级。
 * 这类"规则型"代码最适合做单测——以后有人改了白名单，测试会立刻红。
 */
class RunStateMachineTest {

    @Test
    @DisplayName("正常流程：空闲 → 洗涤 → 脱水 → 结束 → 空闲")
    void normalHappyPath() {
        assertTrue(RunStateMachine.canTransit(RunState.IDLE.getCode(), RunState.WASHING.getCode()));
        assertTrue(RunStateMachine.canTransit(RunState.WASHING.getCode(), RunState.SPINNING.getCode()));
        assertTrue(RunStateMachine.canTransit(RunState.SPINNING.getCode(), RunState.FINISHED.getCode()));
        assertTrue(RunStateMachine.canTransit(RunState.FINISHED.getCode(), RunState.IDLE.getCode()));
    }

    @Test
    @DisplayName("漂洗：脱水后可以回到洗涤再来一轮")
    void spinBackToWashIsAllowed() {
        assertTrue(RunStateMachine.canTransit(RunState.SPINNING.getCode(), RunState.WASHING.getCode()));
    }

    @Test
    @DisplayName("中途取消：洗涤/脱水都可以直接回空闲")
    void cancelBackToIdleIsAllowed() {
        assertTrue(RunStateMachine.canTransit(RunState.WASHING.getCode(), RunState.IDLE.getCode()));
        assertTrue(RunStateMachine.canTransit(RunState.SPINNING.getCode(), RunState.IDLE.getCode()));
    }

    @Test
    @DisplayName("任何状态都可能出故障")
    void anyStateCanGoFault() {
        for (RunState s : RunState.values()) {
            assertTrue(RunStateMachine.canTransit(s.getCode(), RunState.FAULT.getCode()),
                    s.getDesc() + " 应该允许跳到故障");
        }
    }

    @Test
    @DisplayName("非法跳转：空闲不能直接到脱水或结束")
    void illegalFromIdle() {
        assertFalse(RunStateMachine.canTransit(RunState.IDLE.getCode(), RunState.SPINNING.getCode()));
        assertFalse(RunStateMachine.canTransit(RunState.IDLE.getCode(), RunState.FINISHED.getCode()));
    }

    @Test
    @DisplayName("非法跳转：结束待取件不能自己回到洗涤")
    void illegalFromFinished() {
        assertFalse(RunStateMachine.canTransit(RunState.FINISHED.getCode(), RunState.WASHING.getCode()));
    }

    @Test
    @DisplayName("状态没变化是允许的（重复上报同一状态很常见）")
    void sameStateIsAllowed() {
        for (RunState s : RunState.values()) {
            assertTrue(RunStateMachine.canTransit(s.getCode(), s.getCode()));
        }
    }

    @Test
    @DisplayName("越界状态码一律拒绝，避免被兜底成空闲而放行")
    void outOfRangeCodeIsRejected() {
        assertFalse(RunStateMachine.canTransit(9, RunState.IDLE.getCode()));
        assertFalse(RunStateMachine.canTransit(RunState.IDLE.getCode(), -1));
        assertFalse(RunStateMachine.canTransit(null, RunState.IDLE.getCode()));
    }
}

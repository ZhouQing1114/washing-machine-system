package com.washer.common;

import lombok.extern.slf4j.Slf4j;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/**
 * 全局异常处理。
 * 作用：Controller 里不用每个方法都 try-catch，
 * 抛出去的业务异常和参数校验失败都会自动转成统一的 Result 返回。
 */
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    /** 参数校验失败（@Valid 触发），返回第一条错误信息，前端能直接展示 */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleValid(MethodArgumentNotValidException e) {
        FieldError first = e.getBindingResult().getFieldErrors().stream().findFirst().orElse(null);
        String msg = first == null ? "参数不合法" : first.getField() + ": " + first.getDefaultMessage();
        log.warn("参数校验失败: {}", msg);
        return Result.fail(400, msg);
    }

    /** 业务异常，比如设备编号重复、设备不存在 */
    @ExceptionHandler(IllegalArgumentException.class)
    public Result<Void> handleBiz(IllegalArgumentException e) {
        log.warn("业务异常: {}", e.getMessage());
        return Result.fail(400, e.getMessage());
    }

    /** 兜底，避免异常堆栈直接暴露给前端 */
    @ExceptionHandler(Exception.class)
    public Result<Void> handleOther(Exception e) {
        log.error("系统异常", e);
        return Result.fail(500, "服务器内部错误，请联系管理员");
    }
}

package com.washer.common;

import lombok.Data;

/**
 * 统一返回结构。前端（小程序/管理端）只认 {code, msg, data} 这一种格式，
 * 后面所有接口都返回它，避免每个接口自己拼 JSON。
 */
@Data
public class Result<T> {

    private int code;
    private String msg;
    private T data;

    public static <T> Result<T> ok(T data) {
        Result<T> r = new Result<>();
        r.code = 0;
        r.msg = "ok";
        r.data = data;
        return r;
    }

    public static <T> Result<T> ok() {
        return ok(null);
    }

    public static <T> Result<T> fail(String msg) {
        Result<T> r = new Result<>();
        r.code = 500;
        r.msg = msg;
        return r;
    }
}

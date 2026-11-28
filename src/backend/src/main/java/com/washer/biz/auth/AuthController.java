package com.washer.biz.auth;

import com.washer.common.Result;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/auth")
public class AuthController {

    @PostMapping("/login")
    public Result<String> login(@RequestBody LoginRequest request) {
        // TODO: JWT 登录校验
        if ("admin".equals(request.getUsername())
                && "123456".equals(request.getPassword())) {
            return Result.ok("token");
        }
        return Result.fail("账号或密码错误");
    }
}

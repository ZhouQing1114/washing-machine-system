package com.washer.biz.queue;

import com.washer.common.Result;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/queue")
public class QueueController {

    private final WashQueueService washQueueService;

    public QueueController(WashQueueService washQueueService) {
        this.washQueueService = washQueueService;
    }

    @PostMapping("/add")
    public Result<String> add(@RequestParam String userId) {
        return Result.ok(washQueueService.addQueue(userId));
    }

    @GetMapping("/list")
    public Result<List<String>> list() {
        return Result.ok(washQueueService.getQueue());
    }
}

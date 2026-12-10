package com.washer.biz.queue;

import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

@Service
public class WashQueueService {

    private final List<String> queue = new ArrayList<>();

    public String addQueue(String userId) {
        queue.add(userId);
        return "排队成功，当前位置：" + queue.size();
    }

    public List<String> getQueue() {
        return queue;
    }
}

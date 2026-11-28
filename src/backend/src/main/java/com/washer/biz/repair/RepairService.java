package com.washer.biz.repair;

import org.springframework.stereotype.Service;

@Service
public class RepairService {

    public String submitRepair(RepairRequest request) {
        // TODO: 保存报修记录，发布 Spring 事件
        return "报修成功：" + request.getContent();
    }
}

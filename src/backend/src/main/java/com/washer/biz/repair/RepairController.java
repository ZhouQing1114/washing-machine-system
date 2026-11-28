package com.washer.biz.repair;

import com.washer.common.Result;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/repair")
public class RepairController {

    private final RepairService repairService;

    public RepairController(RepairService repairService) {
        this.repairService = repairService;
    }

    @PostMapping("/submit")
    public Result<String> submit(@RequestBody RepairRequest request) {
        return Result.ok(repairService.submitRepair(request));
    }
}

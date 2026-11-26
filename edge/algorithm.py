# 洗衣机电流特征识别算法（简化版）

def classify_state(current_list):
    """
    输入：一秒钟内的电流采样列表，比如 [0.1, 0.2, 5.5, 6.0, 5.8]
    输出：识别出的状态 (0空闲, 1洗涤, 2脱水, 4故障)
    """
    if not current_list:
        return 0

    # 1. 计算平均电流和波动幅度（标准差）
    avg_current = sum(current_list) / len(current_list)
    variance = sum((x - avg_current) ** 2 for x in current_list) / len(current_list)
    std_dev = variance ** 0.5

    # 2. 阈值判断规则
    if avg_current < 0.5:
        return 0  # 空闲
    elif avg_current > 8.5:
        return 4  # 故障
    elif 4.0 <= avg_current <= 8.5:
        if std_dev > 1.0:
            return 1  # 洗涤（波动大）
        else:
            return 2  # 脱水（平稳）
    else:
        return 0

# --- 测试代码 ---
if __name__ == "__main__":
    test_cases = [
        {"expected": 0, "data": [0.0, 0.1, 0.0, 0.2, 0.1], "desc": "空闲状态测试"},
        {"expected": 1, "data": [5.2, 7.5, 4.8, 8.0, 5.1], "desc": "洗涤状态测试"},
        {"expected": 2, "data": [6.0, 6.1, 5.9, 6.0, 6.0], "desc": "脱水状态测试"},
        {"expected": 4, "data": [9.5, 10.0, 9.8, 9.9, 9.5], "desc": "故障状态测试"}
    ]

    print("开始测试算法准确率：\n")
    passed = 0
    for i, case in enumerate(test_cases):
        result = classify_state(case["data"])
        status = "✅ 通过" if result == case["expected"] else "❌ 失败"
        if result == case["expected"]:
            passed += 1
        print(f"用例 {i+1}: {case['desc']} | 期望: {case['expected']} | 实际: {result} | {status}")
    
    accuracy = (passed / len(test_cases)) * 100
    print(f"\n最终准确率: {accuracy}%")
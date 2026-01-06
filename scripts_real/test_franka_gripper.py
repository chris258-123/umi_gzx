#!/usr/bin/env python3
"""
Franka Gripper Test Script (via ZeroRPC)
通过 ZeroRPC 测试 Franka 原装夹爪
"""

import zerorpc
import time
import argparse


def main():
    parser = argparse.ArgumentParser(description="Test Franka Gripper via ZeroRPC")
    parser.add_argument('--robot_ip', type=str, default='localhost',
                        help='Franka interface server IP (NUC IP)')
    parser.add_argument('--robot_port', type=int, default=4242,
                        help='ZeroRPC server port')
    args = parser.parse_args()

    server_addr = f"tcp://{args.robot_ip}:{args.robot_port}"
    print(f"[1] 连接到 Franka Interface Server: {server_addr}")
    
    try:
        client = zerorpc.Client()
        client.connect(server_addr)
        print("✓ 连接成功")
    except Exception as e:
        print(f"✗ 连接失败: {e}")
        return

    # 测试获取夹爪状态
    print("\n[2] 测试 get_gripper_state()...")
    try:
        state = client.get_gripper_state()
        if state is None:
            print("✗ 夹爪未连接")
            return
        print(f"✓ 当前夹爪状态:")
        print(f"   - position (宽度): {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
        print(f"   - max_width (最大宽度): {state['gripper_max_width']:.4f} m")
        print(f"   - is_grasped (是否抓取): {state['gripper_is_grasped']}")
        print(f"   - is_moving (是否移动中): {state['gripper_is_moving']}")
    except Exception as e:
        print(f"✗ 获取状态失败: {e}")
        return

    # 测试打开夹爪
    print("\n[3] 测试 gripper_open() - 打开夹爪到 0.08m (80mm)...")
    try:
        result = client.gripper_open(width=0.08, speed=0.1)
        if result:
            time.sleep(2.0)
            state = client.get_gripper_state()
            print(f"✓ 夹爪已打开, 当前宽度: {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
        else:
            print("✗ 打开失败")
    except Exception as e:
        print(f"✗ 打开夹爪失败: {e}")

    # 测试移动到指定位置
    print("\n[4] 测试 gripper_goto() - 移动到 0.04m (40mm)...")
    try:
        result = client.gripper_goto(width=0.04, speed=0.05, force=10.0)
        if result:
            time.sleep(2.0)
            state = client.get_gripper_state()
            print(f"✓ 夹爪已移动, 当前宽度: {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
        else:
            print("✗ 移动失败")
    except Exception as e:
        print(f"✗ 移动夹爪失败: {e}")

    # 测试抓取
    print("\n[5] 测试 gripper_grasp() - 闭合夹爪进行抓取...")
    try:
        result = client.gripper_grasp(speed=0.05, force=40.0)
        if result:
            time.sleep(2.0)
            state = client.get_gripper_state()
            print(f"✓ 抓取完成")
            print(f"   - 当前宽度: {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
            print(f"   - is_grasped: {state['gripper_is_grasped']}")
        else:
            print("✗ 抓取失败")
    except Exception as e:
        print(f"✗ 抓取失败: {e}")

    # 重新打开
    print("\n[6] 重新打开夹爪...")
    try:
        client.gripper_open(width=0.08, speed=0.1)
        time.sleep(2.0)
        state = client.get_gripper_state()
        print(f"✓ 夹爪已打开, 当前宽度: {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
    except Exception as e:
        print(f"✗ 打开夹爪失败: {e}")

    # 循环测试
    print("\n[7] 循环测试 (开-关 3次)...")
    try:
        for i in range(3):
            print(f"   第 {i+1} 次: 关闭...")
            client.gripper_goto(width=0.01, speed=0.1, force=20.0)
            time.sleep(1.5)
            
            print(f"   第 {i+1} 次: 打开...")
            client.gripper_goto(width=0.07, speed=0.1, force=10.0)
            time.sleep(1.5)
        print("✓ 循环测试完成")
    except Exception as e:
        print(f"✗ 循环测试失败: {e}")

    # 最终状态
    print("\n[8] 最终状态...")
    try:
        state = client.get_gripper_state()
        print(f"   - position: {state['gripper_position']:.4f} m ({state['gripper_position'] * 1000:.2f} mm)")
        print(f"   - is_grasped: {state['gripper_is_grasped']}")
        print(f"   - is_moving: {state['gripper_is_moving']}")
    except Exception as e:
        print(f"✗ 获取状态失败: {e}")

    client.close()
    print("\n========== 测试完成 ==========")


if __name__ == "__main__":
    main()
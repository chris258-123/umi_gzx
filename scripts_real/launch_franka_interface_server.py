import zerorpc
from polymetis import RobotInterface, GripperInterface
import scipy.spatial.transform as st
import numpy as np
import torch
import time

class FrankaInterface:
    def __init__(self):
        self.robot = RobotInterface('localhost')
        # 添加夹爪接口
        try:
            self.gripper = GripperInterface(ip_address='localhost')
            print("[FrankaInterface] Gripper connected successfully")
        except Exception as e:
            print(f"[FrankaInterface] Warning: Gripper connection failed: {e}")
            self.gripper = None

    def get_ee_pose(self):
        data = self.robot.get_ee_pose()
        pos = data[0].numpy()
        quat_xyzw = data[1].numpy()
        rot_vec = st.Rotation.from_quat(quat_xyzw).as_rotvec()
        return np.concatenate([pos, rot_vec]).tolist()
    
    def get_joint_positions(self):
        return self.robot.get_joint_positions().numpy().tolist()
    
    def get_joint_velocities(self):
        return self.robot.get_joint_velocities().numpy().tolist()
    
    def move_to_joint_positions(self, positions, time_to_go):
        self.robot.move_to_joint_positions(
            positions=torch.Tensor(positions),
            time_to_go=time_to_go
        )
    
    def start_cartesian_impedance(self, Kx, Kxd):
        self.robot.start_cartesian_impedance(
            Kx=torch.Tensor(Kx),
            Kxd=torch.Tensor(Kxd)
        )

    def update_desired_ee_pose(self, pose):
        pose = np.asarray(pose)
        self.robot.update_desired_ee_pose(
            position=torch.Tensor(pose[:3]),
            orientation=torch.Tensor(st.Rotation.from_rotvec(pose[3:]).as_quat())
        )

    def terminate_current_policy(self):
        self.robot.terminate_current_policy()

    # ========== 新增夹爪 API ==========
    def get_gripper_state(self):
        """获取夹爪状态，返回格式与 WSGController 兼容"""
        if self.gripper is None:
            return None
        state = self.gripper.get_state()
        return {
            'gripper_position': float(state.width),  # 单位：米
            'gripper_max_width': float(state.max_width),
            'gripper_is_grasped': bool(state.is_grasped),
            'gripper_is_moving': bool(state.is_moving),
            'gripper_timestamp': time.time()
        }
    
    def gripper_goto(self, width, speed=0.1, force=10.0):
        """移动夹爪到指定宽度 (单位：米)"""
        if self.gripper is None:
            return False
        try:
            self.gripper.goto(width=float(width), speed=float(speed), force=float(force))
            return True
        except Exception as e:
            print(f"[FrankaInterface] gripper_goto error: {e}")
            return False
    
    def gripper_grasp(self, speed=0.05, force=40.0):
        """闭合夹爪进行抓取"""
        if self.gripper is None:
            return False
        try:
            self.gripper.grasp(speed=float(speed), force=float(force))
            return True
        except Exception as e:
            print(f"[FrankaInterface] gripper_grasp error: {e}")
            return False
    
    def gripper_open(self, width=0.08, speed=0.1):
        """打开夹爪到指定宽度"""
        return self.gripper_goto(width=width, speed=speed, force=10.0)
    
    def gripper_close(self, speed=0.1, force=40.0):
        """关闭夹爪"""
        return self.gripper_goto(width=0.0, speed=speed, force=force)


s = zerorpc.Server(FrankaInterface())
s.bind("tcp://0.0.0.0:4242")
print("[FrankaInterface] Server started on tcp://0.0.0.0:4242")
s.run()
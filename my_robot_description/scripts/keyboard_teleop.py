#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from pynput import keyboard
import threading


class KeyboardTeleop(Node):

    def __init__(self):
        super().__init__('keyboard_teleop')

        self.publisher = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        self.pressed_keys = set()
        self.lock = threading.Lock()

        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )

        self.listener.start()

        self.timer = self.create_timer(
            0.05, self.publish_velocity
        )

        self.get_logger().info(
            'Hold i=Forward, ,=Backward, j=Left, l=Right'
        )
        self.get_logger().info(
            'Release key = Stop | Ctrl+C = Exit'
        )

    def on_press(self, key):
        try:
            char = key.char.lower()
            with self.lock:
                self.pressed_keys.add(char)
        except (AttributeError, TypeError):
            pass

    def on_release(self, key):
        try:
            char = key.char.lower()
            with self.lock:
                self.pressed_keys.discard(char)
        except (AttributeError, TypeError):
            pass

    def publish_velocity(self):
        with self.lock:
            keys = set(self.pressed_keys)

        msg = Twist()

        if 'i' in keys:
            msg.linear.x = 0.5
        elif ',' in keys:
            msg.linear.x = -0.5

        if 'j' in keys:
            msg.angular.z = 1.0
        elif 'l' in keys:
            msg.angular.z = -1.0

        self.publisher.publish(msg)


def main():
    rclpy.init()
    node = KeyboardTeleop()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.listener.stop()

        stop_msg = Twist()
        node.publisher.publish(stop_msg)

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
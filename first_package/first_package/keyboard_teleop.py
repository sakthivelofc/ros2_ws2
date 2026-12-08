import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty
import select


class KeyboardTeleop(Node):

    def __init__(self):
        super().__init__('keyboard_teleop')

        self.publisher = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        self.settings = termios.tcgetattr(sys.stdin)

        self.get_logger().info(
            "Hold i=Forward, ,=Backward, j=Left, l=Right. Release=Stop. Press q=Quit"
        )

        self.timer = self.create_timer(0.05, self.control_robot)

    def control_robot(self):
        key = self.get_key()

        msg = Twist()

        if key == 'i':
            msg.linear.x = 0.5
        elif key == ',':
            msg.linear.x = -0.5
        elif key == 'j':
            msg.angular.z = 1.0
        elif key == 'l':
            msg.angular.z = -1.0
        elif key == 'q':
            self.publisher.publish(msg)
            rclpy.shutdown()
            return

        self.publisher.publish(msg)

    def get_key(self):
        tty.setraw(sys.stdin.fileno())

        ready, _, _ = select.select([sys.stdin], [], [], 0.05)

        key = sys.stdin.read(1) if ready else ''

        termios.tcsetattr(
            sys.stdin, termios.TCSADRAIN, self.settings
        )

        return key


def main():
    rclpy.init()
    node = KeyboardTeleop()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        msg = Twist()
        node.publisher.publish(msg)
        termios.tcsetattr(
            sys.stdin, termios.TCSADRAIN, node.settings
        )
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

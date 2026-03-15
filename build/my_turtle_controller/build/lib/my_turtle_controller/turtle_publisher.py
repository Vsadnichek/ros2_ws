#!/usr/bin/env python3
"""
Узел-издатель для управления черепашкой в turtlesim.
Поддерживает несколько режимов движения.
"""

import argparse
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import math
import random
import time


class TurtlePublisher(Node):
    def __init__(self, mode="circle"):
        super().__init__("turtle_publisher")

        # Создаём издателя для топика /turtle1/cmd_vel
        self.publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)

        # Таймер для публикации сообщений каждые 0.1 секунды
        timer_period = 0.1  # секунды
        self.timer = self.create_timer(timer_period, self.timer_callback)

        # Выбираем режим движения
        self.mode = mode  # Доступные: 'circle', 'square', 'spiral', 'random'
        self.get_logger().info(f"Запущен узел turtle_publisher в режиме: {self.mode}")

        # Переменные для разных режимов
        self.angle = 0.0
        self.side_counter = 0
        self.spiral_radius = 1.0
        self.step_counter = 0

    def timer_callback(self):
        """Вызывается регулярно для публикации команд движения"""
        msg = Twist()

        if self.mode == "circle":
            self.move_circle(msg)
        elif self.mode == "square":
            self.move_square(msg)
        elif self.mode == "spiral":
            self.move_spiral(msg)
        elif self.mode == "random":
            self.move_random(msg)
        else:
            self.get_logger().warn("Неизвестный режим движения")
            return

        # Публикуем сообщение
        self.publisher.publish(msg)
        self.step_counter += 1

    def move_circle(self, msg):
        """Движение по кругу"""
        # Линейная скорость вперед
        msg.linear.x = 2.0
        # Постоянный поворот для движения по кругу
        msg.angular.z = 1.0

    def move_square(self, msg):
        """Движение по квадрату"""
        # Каждая сторона квадрата - 20 шагов (2 секунды)
        steps_per_side = 20
        steps_per_turn = 10  # 1 секунда на поворот 90 градусов

        # Определяем текущую фазу (4 стороны квадрата)
        cycle_length = steps_per_side + steps_per_turn  # 30 шагов на сторону + поворот
        position_in_cycle = self.side_counter % cycle_length

        if position_in_cycle < steps_per_side:
            # Движение вперед вдоль стороны
            msg.linear.x = 1.0
            msg.angular.z = 0.0
        else:
            # Поворот на 90 градусов (стоим на месте и поворачиваемся)
            msg.linear.x = 0.0
            msg.angular.z = math.pi / 2  # π/2 рад/с ≈ 1.57 рад/с

        self.side_counter += 1

    def move_spiral(self, msg):
        """Движение по спирали"""
        # Увеличиваем радиус спирали со временем
        t = self.step_counter * 0.1  # Время в секундах

        # Линейная скорость растет со временем
        msg.linear.x = 1.0 + 0.1 * t

        # Угловая скорость уменьшается для создания спирали
        msg.angular.z = 2.0 / (1.0 + 0.1 * t)

    def move_random(self, msg):
        """Случайное блуждание"""
        if self.step_counter % 10 == 0:  # Меняем направление каждую секунду
            # Случайная линейная скорость от 0.5 до 2.0
            msg.linear.x = random.uniform(0.5, 2.0)
            # Случайный поворот от -1.5 до 1.5 рад/с
            msg.angular.z = random.uniform(-1.5, 1.5)

        # Сохраняем последнюю скорость до следующего изменения
        if hasattr(self, "last_linear"):
            msg.linear.x = self.last_linear
            msg.angular.z = self.last_angular

        self.last_linear = msg.linear.x
        self.last_angular = msg.angular.z


def main(args=None):
    rclpy.init(args=args)

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        type=str,
        default="circle",
        choices=["circle", "square", "spiral", "random"],
        help="Режим движения черепашки",
    )
    args = parser.parse_args()

    # Создаём узел
    turtle_publisher = TurtlePublisher(mode=args.mode)

    try:
        # Запускаем узел
        rclpy.spin(turtle_publisher)
    except KeyboardInterrupt:
        turtle_publisher.get_logger().info("Остановка узла...")
    finally:
        # Очистка
        turtle_publisher.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

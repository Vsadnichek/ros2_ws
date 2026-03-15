#!/usr/bin/env python3
"""
Узел-подписчик для чтения позиции черепашки в turtlesim.
"""

import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
import math


class TurtleSubscriber(Node):
    def __init__(self):
        super().__init__("turtle_subscriber")

        # Создаём подписчика для топика /turtle1/pose
        self.subscription = self.create_subscription(
            Pose, "/turtle1/pose", self.pose_callback, 10
        )

        # Предотвращаем предупреждение о неиспользуемой переменной
        self.subscription

        # Переменные для хранения истории
        self.last_pose = None
        self.total_distance = 0.0
        self.start_pose = None

        self.get_logger().info(
            "Узел turtle_subscriber запущен. Ожидание данных о позиции черепашки..."
        )

    def pose_callback(self, msg):
        """Обработчик сообщений с позицией черепашки"""
        # Простой вывод позиции
        self.get_logger().info(
            f"Позиция: x={msg.x:.2f}, y={msg.y:.2f}, θ={msg.theta:.2f} рад"
        )

        # Если это первое сообщение, сохраняем как стартовую позицию
        if self.start_pose is None:
            self.start_pose = msg
            self.get_logger().info(f"Стартовая позиция: x={msg.x:.2f}, y={msg.y:.2f}")

        # Вычисляем пройденное расстояние
        if self.last_pose is not None:
            distance = math.sqrt(
                (msg.x - self.last_pose.x) ** 2 + (msg.y - self.last_pose.y) ** 2
            )
            self.total_distance += distance

            # Периодически выводим пройденное расстояние
            if int(self.total_distance * 10) % 10 == 0:
                self.get_logger().info(
                    f"Пройдено расстояние: {self.total_distance:.2f} единиц"
                )

        # Сохраняем текущую позицию для следующего вычисления
        self.last_pose = msg


def main(args=None):
    rclpy.init(args=args)

    # Создаём узел
    turtle_subscriber = TurtleSubscriber()

    try:
        # Запускаем узел
        rclpy.spin(turtle_subscriber)
    except KeyboardInterrupt:
        turtle_subscriber.get_logger().info("Остановка узла...")

        # Выводим итоговую статистику
        if (
            turtle_subscriber.start_pose is not None
            and turtle_subscriber.last_pose is not None
        ):
            final_distance = math.sqrt(
                (turtle_subscriber.last_pose.x - turtle_subscriber.start_pose.x) ** 2
                + (turtle_subscriber.last_pose.y - turtle_subscriber.start_pose.y) ** 2
            )
            turtle_subscriber.get_logger().info(
                f"Итог: пройдено {turtle_subscriber.total_distance:.2f} единиц, "
                f"смещение от старта: {final_distance:.2f} единиц"
            )
    finally:
        # Очистка
        turtle_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

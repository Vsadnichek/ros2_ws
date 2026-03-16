#!/usr/bin/env python3
import sys
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

# Наш action
from my_interfaces.action import SummCalculate

class SummCalculateActionClient(Node):
    def __init__(self, a, b):
        super().__init__('summ_calculate_action_client')
        self._action_client = ActionClient(self, SummCalculate, 'summ_calculate')
        self._goal_handle = None
        self._a = a
        self._b = b

    def send_goal(self):
        """
        Отправка goal: считаем сумму от self._a до self._b.
        """
        goal_msg = SummCalculate.Goal()
        goal_msg.a = self._a
        goal_msg.b = self._b

        # Ждём доступности сервера
        self._action_client.wait_for_server()
        self.get_logger().info(f"Отправляем goal (a={self._a}, b={self._b})...")

        # Асинхронная отправка
        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """
        Вызывается, когда сервер принял (или отклонил) goal.
        """
        self._goal_handle = future.result()
        if not self._goal_handle.accepted:
            self.get_logger().info("Задача отклонена сервером!")
            self._goal_handle = None
            return

        self.get_logger().info("Задача ПРИНЯТА сервером!")

        # Ждём итог (Result)
        self._get_result_future = self._goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        """
        Вызывается при получении feedback от сервера.
        """
        left_to_result = feedback_msg.feedback.left_to_result
        self.get_logger().info(f"[FEEDBACK] Осталось ещё {left_to_result} шагов")

    def get_result_callback(self, future):
        """
        Вызывается, когда сервер завершил задачу (succeed, abort, cancel).
        """
        result = future.result().result
        if result.success:
            self.get_logger().info("Задача завершена УСПЕШНО!")
        else:
            self.get_logger().warn("Задача завершена НЕУДАЧНО (abort/cancel).")
        # Освободим goal_handle, чтобы можно было отправить новый
        self._goal_handle = None


def main(args=None):
    rclpy.init(args=args)

    if len(sys.argv) < 3:
        print("Usage: ros2 run my_calculate_action calculate_action_client <a> <b>")
        sys.exit(1)

    # Устанавливаем значения a и b для вычисления
    a = int(sys.argv[1])
    b = int(sys.argv[2])

    client = SummCalculateActionClient(a, b)
    client.send_goal()

    try:
        rclpy.spin(client)  # Обработка всех колбэков
    except KeyboardInterrupt:
        client.get_logger().info("Остановка по Ctrl+C")
    finally:
        client.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# Импортируем сгенерированный модуль из пакета интерфейсов
from my_interfaces.srv import SetVelocity


class VelocityServiceServer(Node):

    def __init__(self):
        super().__init__('velocity_service_server')

        # Создаём сервис, который будет «слушать» на /set_velocity
        self.srv = self.create_service(
            SetVelocity, 
            'set_velocity',
            self.handle_set_velocity
        )

        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        self.get_logger().info('Service /set_velocity is up and running!')

    def handle_set_velocity(self, request, response):
        """
        Этот метод вызывается при получении запроса.
        :param request: SetVelocity.Request
        :param response: SetVelocity.Response
        """
        linear = request.linear
        angular = request.angular

        self.get_logger().info(f'Received velocity request: linear={linear}, angular={angular}')

        # Создаём сообщение Twist и публикуем его
        twist = Twist()
        twist.linear.x = linear
        twist.angular.z = angular
        self.publisher.publish(twist)

        # Считаем, что сервер «задаёт» эту скорость (пока здесь просто логика-заглушка)
        success = True
        message = f'Velocity is set to linear={linear:.2f}, angular={angular:.2f}'

        # Заполняем поля ответа
        response.success = success
        response.message = message

        return response

def main(args=None):
    rclpy.init(args=args)
    node = VelocityServiceServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

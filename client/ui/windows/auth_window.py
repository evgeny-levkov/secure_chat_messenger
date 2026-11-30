from PyQt6.QtWidgets                    import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QHBoxLayout
from PyQt6.QtCore                       import Qt
from PyQt6.QtCore                       import pyqtSignal
from ...viewmodel.client_viewmodel      import ClientViewModel
from common.dto.reg_auth_result         import RegAuthResult


class AuthWindow(QWidget):
    switch_window = pyqtSignal(int)
    def __init__(self, viewmodel: ClientViewModel) -> None:
        super().__init__()
        self.viewmodel = viewmodel
        self.initialize_ui()
        self.viewmodel.authorized.connect(self.get_switch_window)
        self.viewmodel.registered.connect(self.get_registration_res)

    def initialize_ui(self) -> None:
        self.main_layout = QVBoxLayout()
        self.card = QFrame()
        self.name_label = QLabel('Введите имя пользователя:')
        self.name_widget = QLineEdit()
        self.email_label = QLabel('Введите email пользователя:')
        self.emai_widget = QLineEdit()
        self.password_label = QLabel('Введите пароль:')
        self.password_widget = QLineEdit()
        self.auth_button = QPushButton('Авторизоваться')
        self.registration_button = QPushButton('Зарегистрироваться')
        self.auth_button.clicked.connect(self.authorize)
        self.registration_button.clicked.connect(self.registrate)
        
        self.button_box = QHBoxLayout()
        self.button_box.addWidget(self.auth_button)
        self.button_box.addWidget(self.registration_button)

        self.card_box = QVBoxLayout()
        self.card_box.addWidget(self.name_label)
        self.card_box.addWidget(self.name_widget)
        self.card_box.addWidget(self.email_label)
        self.card_box.addWidget(self.emai_widget)
        self.card_box.addWidget(self.password_label)
        self.card_box.addWidget(self.password_widget)
        self.card_box.addLayout(self.button_box)
        self.card.setLayout(self.card_box)
        self.card.setFixedWidth(500)
        self.main_layout.addStretch()
        self.main_layout.addWidget(self.card, alignment=Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addStretch()

        self.setLayout(self.main_layout)

    def authorize(self) -> None:
        self.viewmodel.authorization(self.emai_widget.text(), self.password_widget.text())

    def registrate(self) -> None:
        self.viewmodel.registration(self.name_widget.text(), self.emai_widget.text(), self.password_widget.text())

    def get_registration_res(self, sig: RegAuthResult) -> None:
        if sig.success:
            QMessageBox.information(self, 'Успе', 'Регистрация прошла успешно')
        else:
            QMessageBox.critical(self, 'Ошибка', 'Ошибка при регистрации')

    def get_switch_window(self, sig: RegAuthResult) -> None:
        if sig.success:
            self.switch_window.emit(sig.user_id)
        else:
            QMessageBox.critical(self, 'Ошибка при авторизации', 'Неверное имя или пароль')
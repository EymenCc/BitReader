import sys
import os
import base64
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout,
                             QHBoxLayout, QWidget, QFileDialog, QPushButton, QDialog)
from PyQt6.QtGui import QPixmap, QImage, QAction, QFont, QIcon
from PyQt6.QtCore import Qt, QSize
from PIL import Image

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("About BitReader")
        self.setFixedSize(400, 250)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        self.setStyleSheet("background-color: #ffffff;")

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 15)
        main_layout.setSpacing(15)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(25)

        self.lbl_logo = QLabel(self)
        self.lbl_logo.setFixedSize(120, 150)
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        project_folder = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(project_folder, "logo.png")

        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(120, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.lbl_logo.setPixmap(scaled_pixmap)
        else:
            self.lbl_logo.setText("[ B ]")
            self.lbl_logo.setStyleSheet("background-color: #00a2e8; color: white; font-size: 36px; font-weight: bold; border-radius: 4px;")

        text_layout = QVBoxLayout()
        text_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        text_layout.setSpacing(8)

        lbl_version = QLabel("Version: 2.1.10", self)
        lbl_author = QLabel("Author: EymenCc", self)
        lbl_written = QLabel("Written In: Python", self)

        font_regular = QFont("Segoe UI", 11)
        font_bold = QFont("Segoe UI", 11, QFont.Weight.Bold)

        lbl_version.setFont(font_regular)
        lbl_author.setFont(font_regular)
        lbl_written.setFont(font_bold)

        text_layout.addWidget(lbl_version)
        text_layout.addWidget(lbl_author)
        text_layout.addWidget(lbl_written)

        content_layout.addWidget(self.lbl_logo)
        content_layout.addLayout(text_layout)
        main_layout.addLayout(content_layout)

        self.btn_ok = QPushButton("OK", self)
        self.btn_ok.setFixedSize(100, 30)
        self.btn_ok.setStyleSheet("""
            QPushButton {
                border: 2px solid #00a2e8;
                background-color: #ffffff;
                color: #000000;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton {
                background-color: #f0f8ff;
            }
            QPushButton:pressed {
                background-color: #e0f0ff;
            }
        """)
        self.btn_ok.clicked.connect(self.accept)

        main_layout.addWidget(self.btn_ok, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(main_layout)

class BitReader(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BitReader")
        self.setGeometry(100, 100, 600, 650)
        self.current_image_path = ""

        self.project_folder = os.path.dirname(os.path.abspath(__file__))
        self.image_path = os.path.join(self.project_folder, "trashcan.png")

        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("File")
        open_action = QAction("Open", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.open_image)
        file_menu.addAction(open_action)

        help_menu = menu_bar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 15, 20, 20)
        left_layout.setSpacing(15)

        self.btn_delete = QPushButton(self)
        self.btn_delete.setIcon(QIcon(self.image_path))
        self.btn_delete.setIconSize(QSize(35, 35))
        self.btn_delete.setFixedSize(40, 40)
        self.btn_delete.clicked.connect(self.close_image)
        self.btn_delete.setToolTip("Close")

        self.btn_delete.setStyleSheet("""
            QPushButton {
                border: none;
                background: transparent;
                opacity: 0.3;
            }
        """)

        from PyQt6.QtWidgets import QGraphicsOpacityEffect
        self.opacity_effect = QGraphicsOpacityEffect()
        self.opacity_effect.setOpacity(0.5)
        self.btn_delete.setGraphicsEffect(self.opacity_effect)

        self.lbl_info_title = QLabel("Info", self)
        font_title = QFont("Segoe UI", 12, QFont.Weight.Bold)
        self.lbl_info_title.setFont(font_title)

        self.lbl_file = QLabel("File: -", self)
        self.lbl_resolution = QLabel("Resolution: -", self)

        font_text = QFont("Segoe UI", 10)
        self.lbl_file.setFont(font_text)
        self.lbl_resolution.setFont(font_text)

        left_layout.addWidget(self.btn_delete, alignment=Qt.AlignmentFlag.AlignLeft)
        left_layout.addWidget(self.lbl_info_title)
        left_layout.addWidget(self.lbl_file)
        left_layout.addWidget(self.lbl_resolution)
        left_layout.addStretch()

        left_widget = QWidget()
        left_widget.setLayout(left_layout)
        left_widget.setFixedWidth(180)

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(10, 15, 10, 10)
        right_layout.setSpacing(10)

        right_layout.insertSpacing(0, 45)

        self.lbl_image = QLabel("Viewer", self)
        self.lbl_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_image.setStyleSheet("border: none; background-color: #6e6e6e; color: #222222; font-size: 24px; font-family: 'Segoe UI', Arial;")

        right_layout.addWidget(self.lbl_image, stretch=1)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(left_widget)
        main_layout.addWidget(right_widget, stretch=1)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        self.showMaximized()

    def show_about(self):
        dialog = AboutDialog(self)
        dialog.exec()

    def open_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.webp *.gif)"
        )

        if file_path:
            self.current_image_path = file_path

            img = Image.open(file_path)
            org_width, org_height = img.size

            viewer_w = self.lbl_image.width() - 20
            viewer_h = self.lbl_image.height() - 20

            img.thumbnail((viewer_w, viewer_h))

            img = img.convert("RGBA")
            data = img.tobytes("raw", "RGBA")
            qim = QImage(data, img.size[0], img.size[1], QImage.Format.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qim)

            self.lbl_image.setPixmap(pixmap)
            self.lbl_image.setText("")

            file_name = os.path.basename(file_path)
            self.lbl_file.setText(f"File: {file_name}")
            self.lbl_resolution.setText(f"Resolution: {org_width}x{org_height}")

            self.opacity_effect.setOpacity(1.0)

    def close_image(self):
        if self.current_image_path:
            self.current_image_path = ""

            self.lbl_image.clear()
            self.lbl_image.setText("Viewer")

            self.lbl_file.setText("File: -")
            self.lbl_resolution.setText("Resolution: -")

            self.opacity_effect.setOpacity(0.3)

if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QMainWindow { background-color: #ffffff; }
                      
        QMenuBar {
            background-color: #ffffff;
            color: #333333;
            border-bottom: 1px solid #e0e0e0;
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        QMenuBar::item:selected {
            background-color: #f0f0f0;
        }
        QMenu {
            background-color: #ffffff;
            color: #333333;
            border: 1px solid #ccc;
        }
        QMenu::item:selected {
            background-color: #007acc;
            color: white;
        }
                      
        QLabel { color: #333333; font-family: 'Segoe UI', Arial, sans-serif; }
    """)

    window = BitReader()
    window.show()
    sys.exit(app.exec())
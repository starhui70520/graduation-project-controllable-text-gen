import os
import sys
import yaml
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget, QDockWidget, QButtonGroup
from PySide6.QtCore import Qt, QPoint, Signal
from qfluentwidgets import ToggleButton, TransparentPushButton, MessageBox, RoundMenu, Action
from qfluentwidgets import FluentIcon as FIF
from create_prompt_box import CustomMessageBox

class MyButton(ToggleButton):
    deleted = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)

    def contextMenuEvent(self, event):
        menu = RoundMenu(parent=self)
        action = Action("删除", self)
        menu.addAction(action)
        action.triggered.connect(self.onRightClick)
        menu.exec_(event.globalPos())

    def onRightClick(self):
        self.deleted.emit()


class FloatingWidget(QDockWidget):
    prompt_changed = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(Qt.Tool)
        self.setFixedWidth(123)
        self.setWindowTitle("Prompt列表")
        self.setFeatures(QDockWidget.NoDockWidgetFeatures)

        self.dockwidget = QWidget()
        self.docklayout = QVBoxLayout()
        self.dockwidget.setLayout(self.docklayout)
        self.docklayout.setAlignment(Qt.AlignTop)
        self.setWidget(self.dockwidget)

        self.create_propmt = TransparentPushButton(FIF.ADD, "新建提示")
        self.create_propmt.clicked.connect(self.create_prompt)
        self.docklayout.addWidget(self.create_propmt)

        self.prompt_filepath = ""

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        self.mainself = self

        self.prompt = ""
        self.regcode = ""

    def set_MessageBox(self, mainself):
        self.mainself = mainself

    def create_prompt(self):
        pass
        w = CustomMessageBox(self.mainself)
        w.create_result.connect(self.set_prompt_filepath)
        w.exec()

    def set_prompt_filepath(self, prompt_filepath):
        if prompt_filepath == "":
            title = 'Prompt创建失败'
            content = """请检查Prompt命名是否重复以及路径是否规范"""
            w = MessageBox(title, content, self.mainself)
            w.show()
        else:
            self.prompt_filepath = prompt_filepath

            files = os.listdir(self.prompt_filepath)
            yaml_files = [f.replace('.yaml', '') for f in files if f.endswith('.yaml')]

            # 存储已创建按钮的名称
            created_buttons = [button.text() for button in self.button_group.buttons()]

            # 为每个 YAML 文件创建按钮（如果还不存在的话）
            for yaml_file in yaml_files:
                if yaml_file not in created_buttons:
                    button = MyButton(yaml_file)
                    button.clicked.connect(self.onButtonClicked)
                    button.deleted.connect(self.delete_button)
                    self.button_group.addButton(button)
                    self.docklayout.addWidget(button)


    def move_to_mainwindow(self, mainwindow_pos):
        self.move(mainwindow_pos + QPoint(-125, 0))

    def onButtonClicked(self):
        clicked_button = self.sender()
        if isinstance(clicked_button, ToggleButton):
            button_text = clicked_button.text()

            yaml_file_path = os.path.join(self.prompt_filepath, rf"{button_text}.yaml")

            with open(yaml_file_path, 'r', encoding='utf-8') as file:
                yaml_data = yaml.safe_load(file)

            if 'data' in yaml_data and isinstance(yaml_data['data'], list):
                # 假设每个文件中只有一组数据，直接取第一个
                first_entry = yaml_data['data'][0]
                if 'prompt' in first_entry and 'regcode' in first_entry:
                    self.prompt = first_entry['prompt']
                    self.regcode = first_entry['regcode']
                    self.prompt_changed.emit(self.prompt, self.regcode)
                    print(f"Prompt: {self.prompt}, Regcode: {self.regcode}")
                else:
                    print("Invalid YAML structure: 'prompt' and 'regcode' keys are missing.")
            else:
                print("Invalid YAML structure: 'data' key is missing or not a list.")
    
    def delete_button(self):
        clicked_button = self.sender()
        if isinstance(clicked_button, MyButton):
            button_text = clicked_button.text()
            yaml_file_path = os.path.join(self.prompt_filepath, rf"{button_text}.yaml")
            os.remove(yaml_file_path)
            clicked_button.deleteLater()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    directory = "prompt_config/"  # 替换为你的文件目录路径
    ex = FloatingWidget()
    ex.set_prompt_filepath(directory)
    ex.show()
    sys.exit(app.exec())
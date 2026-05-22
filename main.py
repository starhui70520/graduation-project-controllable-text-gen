import os
import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QDockWidget, QHBoxLayout, QCompleter, QStackedWidget
from PySide6.QtCore import Qt, QPoint, QUrl, QThread, Signal
from qframelesswindow import AcrylicWindow
from qfluentwidgets import ToggleButton, TransparentPushButton, PrimaryPushButton, SubtitleLabel, LineEdit, MessageBoxBase, PushButton, BodyLabel, TextEdit, Pivot, StateToolTip
from qfluentwidgets import FluentIcon as FIF
from code_edit import CodeEditor
from create_prompt_box import CustomMessageBox
from prompt_dock import FloatingWidget
from llama_cpp import Llama


class InferThread(QThread):
    result = Signal(str)

    def __init__(self, user_input, prompt, parent=None):
        super().__init__(parent)
        self.prompt = prompt
        self.user_input = user_input
        self.llm = Llama(model_path="qwen1_5-14b-chat-q4_0.gguf")

    def run(self):
        # 调用模型进行推理
        # 假设模型返回一个结果
        response_data = self.llm.create_chat_completion(
        messages = [
            {"role": "system", "content": self.prompt},
            {"role": "user", "content": self.user_input}
        ])
        result = response_data['choices'][0]['message']['content']
        self.result.emit(result)
        

class MainWindow(AcrylicWindow):
    def __init__(self):
        super().__init__()

        self.floating_widget = FloatingWidget()
        self.floating_widget.prompt_changed.connect(self.update_prompt)
        self.floating_widget.show()

        self.directory = "prompt_config/" 

        self.floating_widget.set_prompt_filepath(self.directory)
        self.floating_widget.set_MessageBox(self)

        self.mainspace_layout = QVBoxLayout()
        self.workspace_layout = QHBoxLayout()
        self.toolspace_layout = QHBoxLayout()

        self.setLayout(self.mainspace_layout)
        self.mainspace_layout.setContentsMargins(7, 32, 7, 7)
        self.mainspace_layout.addLayout(self.workspace_layout)
        self.mainspace_layout.addLayout(self.toolspace_layout)

        self.workspace_layout_init()
        self.toolspace_layout_init()

        self.user_input = ""
        self.prompt = ""
        self.RegCode = ""
        self.stateTooltip = None

    def moveEvent(self, event):
        # 检查 floating_widget 是否已初始化
        if hasattr(self, 'floating_widget'):
            self.floating_widget.move_to_mainwindow(self.pos())
        else:
            print("floating_widget has not been initialized yet.")
        super().moveEvent(event)

    def workspace_layout_init(self):
        self.workspace_inputlayout = QVBoxLayout()
        self.workspace_outputlayout = QVBoxLayout()
        self.workspace_layout.addLayout(self.workspace_inputlayout)
        self.workspace_layout.addLayout(self.workspace_outputlayout)
        

        self.workspace_inputlabe = BodyLabel()
        self.workspace_inputlabe.setText("原文")
        self.workspace_inputlineedit = TextEdit()
        self.workspace_inputlayout.addWidget(self.workspace_inputlabe)
        self.workspace_inputlayout.addWidget(self.workspace_inputlineedit)

        self.workspace_outputlabe = BodyLabel()
        self.workspace_outputlabe.setText("回复")
        self.workspace_outputlineedit = TextEdit()
        self.workspace_outputlineedit.setReadOnly(True)
        self.workspace_outputlayout.addWidget(self.workspace_outputlabe)
        self.workspace_outputlayout.addWidget(self.workspace_outputlineedit)

    def toolspace_layout_init(self):
        self.toolspace_send = PrimaryPushButton()
        self.toolspace_send.setText("发送")
        self.toolspace_send.clicked.connect(self.send_message)
        self.toolspace_layout.addWidget(self.toolspace_send)
    
    def update_prompt(self, prompt, RegCode):
        self.prompt = prompt
        self.RegCode = RegCode

    def send_message(self):
        self.user_input = self.workspace_inputlineedit.toPlainText()
        self.infer_thread = InferThread(self.user_input, self.prompt)
        self.infer_thread.result.connect(self.update_output)
        self.infer_thread.start()
        self.stateTooltip = StateToolTip('模型正在思考', '本地CPU运行时间较长', self)
        self.stateTooltip.move(240, 32)
        self.stateTooltip.show()

    def update_output(self, result_in):
        self.result = ""
        if self.RegCode != "":
            try:
                exec(self.RegCode)
            except Exception as e:
                print("An error occurred during execution:", e)
        else:
            self.result = result_in

        self.workspace_outputlineedit.setText(self.result)

        self.stateTooltip.setContent('模型推理成功！ 😆')
        self.stateTooltip.setState(True)
        self.stateTooltip = None


if __name__ == "__main__":
    app = QApplication(sys.argv)

    main_window = MainWindow()
    main_window.show()

    sys.exit(app.exec())
import os
import sys
import yaml
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QDockWidget, QHBoxLayout, QCompleter, QStackedWidget
from PySide6.QtCore import Qt, QPoint, QUrl, QThread, Signal
from qframelesswindow import AcrylicWindow
from qfluentwidgets import MessageBox, InfoBarIcon, TransparentPushButton, SubtitleLabel, LineEdit, MessageBoxBase, PushButton, BodyLabel, TextEdit, Pivot
from qfluentwidgets import FluentIcon as FIF
from code_edit import CodeEditor


class CustomMessageBox(MessageBoxBase):
    """ Custom message box """
    create_result = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.pivot = Pivot(self)
        self.stackedWidget = QStackedWidget(self)

        self.create_prompt_widget = QWidget()
        self.create_RegCode_widget = QWidget()

        self.addSubInterface(self.create_prompt_widget, 'create_prompt_widget', '新建Prompt')
        self.addSubInterface(self.create_RegCode_widget, 'create_RegCode_widget', '高级选项')


        self.viewLayout.addWidget(self.pivot, 0)
        self.viewLayout.addWidget(self.stackedWidget)
        self.viewLayout.setContentsMargins(30, 0, 30, 30)

        self.stackedWidget.currentChanged.connect(self.onCurrentIndexChanged)
        self.stackedWidget.setCurrentWidget(self.create_prompt_widget)
        self.pivot.setCurrentItem(self.create_prompt_widget.objectName())

        self.create_prompt_layout = QVBoxLayout()
        self.create_prompt_widget.setLayout(self.create_prompt_layout)

        self.NameLineEdit = LineEdit(self)

        self.NameLabel = BodyLabel()
        self.NameLabel.setText("设置Prompt名称:")

        self.NameLineEdit.setPlaceholderText('输入名称-最多五个字符')
        self.NameLineEdit.setMaxLength(5)
        self.NameLineEdit.setClearButtonEnabled(True)

        # add widget to view layout
        self.create_prompt_layout.addWidget(self.NameLabel)
        self.create_prompt_layout.addWidget(self.NameLineEdit)

        self.PromptLabel = BodyLabel()
        self.PromptLabel.setText("设置Prompt:")

        self.PromptEdit = TextEdit()

        self.create_prompt_layout.addWidget(self.PromptLabel)
        self.create_prompt_layout.addWidget(self.PromptEdit)

        self.create_RegCode_layout = QVBoxLayout()
        self.create_RegCode_widget.setLayout(self.create_RegCode_layout)


        self.RegCodeLabel = BodyLabel()
        self.RegCodeLabel.setText("设置格式化代码(输入/输出变量名应为result):")
        
        self.RegCodeEdit = CodeEditor()

        self.execcodeLabel = BodyLabel()
        self.execcodeLabel.setText("执行代码:")

        self.execcodebutton = PushButton(FIF.PLAY, "开始运行")
        self.execcodebutton.clicked.connect(self.onExecCode)
        
        self.resultLabel = BodyLabel()
        self.resultLabel.setText("使用高级选项需运行成功后方可创建")
        
        self.create_RegCode_layout.addWidget(self.RegCodeLabel)
        self.create_RegCode_layout.addWidget(self.RegCodeEdit)
        # self.create_RegCode_layout.addWidget(self.testinputLabel)
        # self.create_RegCode_layout.addWidget(self.testinputLineEdit)
        # self.create_RegCode_layout.addWidget(self.testoutputLineEdit)
        self.create_RegCode_layout.addWidget(self.execcodeLabel)
        self.create_RegCode_layout.addWidget(self.execcodebutton)
        self.create_RegCode_layout.addWidget(self.resultLabel)
        
        # change the text of button
        self.yesButton.setText('创建')
        self.cancelButton.setText('取消')

        self.widget.setMinimumWidth(350)
        self.yesButton.setDisabled(True)     

        self.yesButton.clicked.connect(self.onYesButtonClicked)

        self.RegCodeEdit.textChanged.connect(self.Regcheck)
        self.NameLineEdit.textChanged.connect(self.oncheck)
        self.PromptEdit.textChanged.connect(self.oncheck)
        self.RegCodeStart = False
        self.directory = "prompt_config/" 


    
    def Regcheck(self):
        self.RegCodeStart = False
        self.resultLabel.setText("使用高级选项需运行成功后方可创建")
        self.oncheck()

    def oncheck(self):
        print(self.RegCodeStart)
        self.yesButton.setEnabled(self.checkdata())

    def checkdata(self):
        if self.NameLineEdit.text() == "":
            return False
        if self.PromptEdit.toPlainText() == "":
            return False
        if self.RegCodeEdit.toPlainText() != "" and not self.RegCodeStart:
            return False
        return True

    def createDisabled(self, text):
        self.yesButton.setDisabled(QUrl(text).isValid())

    def createEnabled(self, text):
        self.yesButton.setEnabled(QUrl(text).isValid())

    def addSubInterface(self, widget: QWidget, objectName, text):
        widget.setObjectName(objectName)
        self.stackedWidget.addWidget(widget)
        self.pivot.addItem(
            routeKey=objectName,
            text=text,
            onClick=lambda: self.stackedWidget.setCurrentWidget(widget)
        )

    def onCurrentIndexChanged(self, index):
        widget = self.stackedWidget.widget(index)
        self.pivot.setCurrentItem(widget.objectName())

    def onExecCode(self):
        result_in = ""
        try:
            exec(self.RegCodeEdit.toPlainText())
            self.RegCodeStart = True
            self.oncheck()
            self.resultLabel.setText("执行成功！")
            
        except Exception as e:
            print("An error occurred during execution:", e)
            self.RegCodeStart = False
            self.resultLabel.setText("执行失败！请检查代码")

    def onYesButtonClicked(self):
        data = [
            {"prompt": self.PromptEdit.toPlainText(), "regcode": self.RegCodeEdit.toPlainText(), "name": self.NameLineEdit.text()},
        ]
        file_name = self.directory + self.NameLineEdit.text() + ".yaml"

        # 检查文件是否已存在
        if os.path.exists(file_name):
            self.create_result.emit("")

        else:
            # 如果文件不存在，则写入YAML文件
            with open(file_name, "w") as f:
                yaml.dump({"data": data}, f)
            self.create_result.emit(self.directory)

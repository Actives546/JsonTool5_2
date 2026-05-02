import sys
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QVBoxLayout, QHBoxLayout,
    QWidget, QPushButton, QFileDialog, QMessageBox, QLabel
)
from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QFont, QColor, QPalette
from PyQt6.QtCore import Qt, QRegularExpression


class JsonSyntaxHighlighter(QSyntaxHighlighter):
    """JSON语法高亮器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 定义不同元素的格式
        self.formats = {}
        
        # 关键字格式（true, false, null）
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#0000FF"))
        keyword_format.setFontWeight(QFont.Weight.Bold)
        self.formats["keyword"] = keyword_format
        
        # 字符串格式
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#008000"))
        self.formats["string"] = string_format
        
        # 数字格式
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#FF0000"))
        self.formats["number"] = number_format
        
        # 语法规则
        self.rules = []
        
        # 关键字规则
        keywords = ["true", "false", "null"]
        for keyword in keywords:
            pattern = QRegularExpression(r'\b' + keyword + r'\b')
            self.rules.append((pattern, self.formats["keyword"]))
        
        # 字符串规则（双引号）
        string_pattern = QRegularExpression(r'"[^"\\]*(\\.[^"\\]*)*"')
        self.rules.append((string_pattern, self.formats["string"]))
        
        # 数字规则
        number_pattern = QRegularExpression(r'\b[+-]?\d+(\.\d+)?([eE][+-]?\d+)?\b')
        self.rules.append((number_pattern, self.formats["number"]))
    
    def highlightBlock(self, text):
        """高亮文本块"""
        for pattern, format in self.rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)


class JsonToolWindow(QMainWindow):
    """JSON转换工具主窗口"""
    
    def __init__(self):
        super().__init__()
        
        # 设置窗口属性
        self.setWindowTitle("JSON转换工具")
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)
        
        # 当前打开的文件路径
        self.current_file_path = None
        
        # 初始化UI
        self.init_ui()
        
        # 设置语法高亮
        self.highlighter = JsonSyntaxHighlighter(self.text_edit.document())
    
    def init_ui(self):
        """初始化用户界面"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 创建顶部按钮栏
        button_layout = QHBoxLayout()
        
        # 打开文件按钮
        open_button = QPushButton("打开文件")
        open_button.clicked.connect(self.open_file)
        open_button.setMinimumWidth(100)
        button_layout.addWidget(open_button)
        
        # 保存文件按钮
        save_button = QPushButton("保存文件")
        save_button.clicked.connect(self.save_file)
        save_button.setMinimumWidth(100)
        button_layout.addWidget(save_button)
        
        # 另存为按钮
        save_as_button = QPushButton("另存为")
        save_as_button.clicked.connect(self.save_file_as)
        save_as_button.setMinimumWidth(100)
        button_layout.addWidget(save_as_button)
        
        # 分隔符
        button_layout.addSpacing(20)
        
        # 格式化按钮
        format_button = QPushButton("格式化JSON")
        format_button.clicked.connect(self.format_json)
        format_button.setMinimumWidth(100)
        button_layout.addWidget(format_button)
        
        # 压缩按钮
        compress_button = QPushButton("压缩JSON")
        compress_button.clicked.connect(self.compress_json)
        compress_button.setMinimumWidth(100)
        button_layout.addWidget(compress_button)
        
        # 校验按钮
        validate_button = QPushButton("校验JSON")
        validate_button.clicked.connect(self.validate_json)
        validate_button.setMinimumWidth(100)
        button_layout.addWidget(validate_button)
        
        # 分隔符
        button_layout.addSpacing(20)
        
        # 复制按钮
        copy_button = QPushButton("复制全部")
        copy_button.clicked.connect(self.copy_all)
        copy_button.setMinimumWidth(100)
        button_layout.addWidget(copy_button)
        
        # 清空按钮
        clear_button = QPushButton("清空")
        clear_button.clicked.connect(self.clear_text)
        clear_button.setMinimumWidth(100)
        button_layout.addWidget(clear_button)
        
        # 添加弹簧
        button_layout.addStretch()
        
        # 添加按钮布局到主布局
        main_layout.addLayout(button_layout)
        
        # 创建状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: green; font-weight: bold;")
        main_layout.addWidget(self.status_label)
        
        # 创建文本编辑区域
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("在此输入或粘贴JSON内容...")
        self.text_edit.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.text_edit.setFont(QFont("Consolas", 11))
        main_layout.addWidget(self.text_edit)
        
        # 创建状态栏
        self.statusBar().showMessage("就绪")
    
    def open_file(self):
        """打开JSON文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "打开JSON文件",
            "",
            "JSON文件 (*.json);;文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                self.text_edit.setPlainText(content)
                self.current_file_path = file_path
                self.status_label.setText(f"已打开: {file_path}")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
                self.statusBar().showMessage(f"已打开: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"打开文件失败: {str(e)}")
    
    def save_file(self):
        """保存文件"""
        if self.current_file_path:
            try:
                content = self.text_edit.toPlainText()
                with open(self.current_file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                
                self.status_label.setText(f"已保存: {self.current_file_path}")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
                self.statusBar().showMessage(f"已保存: {self.current_file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存文件失败: {str(e)}")
        else:
            self.save_file_as()
    
    def save_file_as(self):
        """另存为文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存JSON文件",
            "",
            "JSON文件 (*.json);;文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                content = self.text_edit.toPlainText()
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                
                self.current_file_path = file_path
                self.status_label.setText(f"已保存: {file_path}")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
                self.statusBar().showMessage(f"已保存: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存文件失败: {str(e)}")
    
    def format_json(self):
        """格式化JSON"""
        content = self.text_edit.toPlainText().strip()
        if not content:
            self.status_label.setText("没有内容需要格式化")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")
            return
        
        try:
            # 解析JSON
            json_data = json.loads(content)
            # 格式化JSON
            formatted_json = json.dumps(json_data, indent=4, ensure_ascii=False)
            # 设置到文本编辑框
            self.text_edit.setPlainText(formatted_json)
            
            self.status_label.setText("JSON格式化成功")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.statusBar().showMessage("JSON格式化成功")
            
        except json.JSONDecodeError as e:
            error_msg = f"JSON格式错误: 行 {e.lineno}, 列 {e.colno} - {e.msg}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.warning(self, "格式错误", error_msg)
        except Exception as e:
            error_msg = f"格式化失败: {str(e)}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.critical(self, "错误", error_msg)
    
    def compress_json(self):
        """压缩JSON"""
        content = self.text_edit.toPlainText().strip()
        if not content:
            self.status_label.setText("没有内容需要压缩")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")
            return
        
        try:
            # 解析JSON
            json_data = json.loads(content)
            # 压缩JSON（无空格）
            compressed_json = json.dumps(json_data, separators=(',', ':'), ensure_ascii=False)
            # 设置到文本编辑框
            self.text_edit.setPlainText(compressed_json)
            
            self.status_label.setText("JSON压缩成功")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.statusBar().showMessage("JSON压缩成功")
            
        except json.JSONDecodeError as e:
            error_msg = f"JSON格式错误: 行 {e.lineno}, 列 {e.colno} - {e.msg}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.warning(self, "格式错误", error_msg)
        except Exception as e:
            error_msg = f"压缩失败: {str(e)}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.critical(self, "错误", error_msg)
    
    def validate_json(self):
        """校验JSON格式"""
        content = self.text_edit.toPlainText().strip()
        if not content:
            self.status_label.setText("没有内容需要校验")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")
            return
        
        try:
            # 尝试解析JSON
            json.loads(content)
            
            self.status_label.setText("JSON格式正确 ✓")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.statusBar().showMessage("JSON格式正确")
            QMessageBox.information(self, "校验结果", "JSON格式正确！")
            
        except json.JSONDecodeError as e:
            error_msg = f"JSON格式错误: 行 {e.lineno}, 列 {e.colno} - {e.msg}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.warning(self, "校验结果", f"JSON格式错误:\n\n行: {e.lineno}\n列: {e.colno}\n错误: {e.msg}")
        except Exception as e:
            error_msg = f"校验失败: {str(e)}"
            self.status_label.setText(error_msg)
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            QMessageBox.critical(self, "错误", error_msg)
    
    def copy_all(self):
        """复制全部内容到剪贴板"""
        content = self.text_edit.toPlainText()
        if not content:
            self.status_label.setText("没有内容可复制")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")
            return
        
        clipboard = QApplication.clipboard()
        clipboard.setText(content)
        
        self.status_label.setText("已复制到剪贴板")
        self.status_label.setStyleSheet("color: green; font-weight: bold;")
        self.statusBar().showMessage("已复制到剪贴板")
    
    def clear_text(self):
        """清空文本内容"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空所有内容吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.text_edit.clear()
            self.current_file_path = None
            self.status_label.setText("已清空内容")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.statusBar().showMessage("已清空内容")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle("Fusion")
    
    # 创建主窗口
    window = JsonToolWindow()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

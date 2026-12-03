import sys
from pathlib import Path

from PyQt5.QtSql import QSqlDatabase, QSqlQuery, QSqlQueryModel
from PyQt5.QtWidgets import (
    QAction, QApplication, QComboBox, QFileDialog, QGridLayout, QMainWindow,
    QMessageBox, QPushButton, QTableView, QTabWidget, QVBoxLayout, QWidget,
)


class WeatherBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Метеостанции — просмотр базы данных")
        self.resize(760, 470)
        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setConnectOptions("QSQLITE_OPEN_READONLY")

        menu = self.menuBar().addMenu("База данных")
        self.open_action = QAction("Set connection", self)
        self.close_action = QAction("Close connection", self)
        menu.addActions([self.open_action, self.close_action])
        self.open_action.triggered.connect(self.choose_database)
        self.close_action.triggered.connect(self.close_database)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        controls = QGridLayout()
        layout.addLayout(controls)
        self.names = QPushButton("Имена объектов")
        self.columns = QComboBox()
        self.columns.setPlaceholderText("Выберите столбец")
        self.columns.setAccessibleName("Столбец sqlite_master")
        self.table_buttons = []
        self.table_controls = QGridLayout()
        controls.addWidget(self.names, 0, 0)
        controls.addWidget(self.columns, 0, 1)
        layout.addLayout(self.table_controls)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        self.models = []
        for title in ("Каталог БД", "Имена объектов", "Столбец каталога"):
            self.add_result_tab(title)

        self.names.clicked.connect(lambda: self.show_query(1, "SELECT name FROM sqlite_master"))
        self.columns.activated[str].connect(self.show_column)
        self.close_database()

    def choose_database(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите базу SQLite", str(Path(__file__).resolve().parent),
            "Базы SQLite (*.db *.sqlite *.sqlite3);;Все файлы (*)",
        )
        if path:
            self.open_database(path)

    def open_database(self, path):
        self.close_database()
        self.db.setDatabaseName(path)
        if not self.db.open():
            QMessageBox.warning(self, "Ошибка подключения", self.db.lastError().text())
            return
        if not self.show_query(0, "SELECT * FROM sqlite_master"):
            self.close_database()
            return
        record = self.models[0].record()
        self.columns.addItems([record.fieldName(i) for i in range(record.count())])
        self.columns.setCurrentIndex(-1)
        self.names.setEnabled(True)
        self.columns.setEnabled(True)
        self.close_action.setEnabled(True)
        query = QSqlQuery(self.db)
        if not query.exec_(
            "SELECT name FROM sqlite_master WHERE type = 'table' "
            "AND name NOT GLOB 'sqlite_*' ORDER BY rowid"
        ):
            QMessageBox.warning(self, "Ошибка SQL", query.lastError().text())
            self.close_database()
            return
        while query.next():
            self.add_table(query.value(0))
        self.statusBar().showMessage(f"Открыта база: {Path(path).name}")

    def add_result_tab(self, title):
        view = QTableView()
        model = QSqlQueryModel(view)
        view.setModel(model)
        view.setAlternatingRowColors(True)
        self.models.append(model)
        return self.tabs.addTab(view, title)

    def add_table(self, name):
        title = name.replace("&", "&&")
        index = self.add_result_tab(title)
        identifier = name.replace('"', '""')
        button = QPushButton(title)
        button.clicked.connect(lambda: self.show_query(index, f'SELECT * FROM "{identifier}"'))
        row, column = divmod(len(self.table_buttons), 2)
        self.table_controls.addWidget(button, row, column)
        self.table_buttons.append(button)

    def show_column(self, name):
        if self.columns.findText(name) >= 0:
            self.show_query(2, f'SELECT "{name}" FROM sqlite_master')

    def show_query(self, index, sql):
        model = self.models[index]
        model.setQuery(sql, self.db)
        if model.lastError().isValid():
            QMessageBox.warning(self, "Ошибка SQL", model.lastError().text())
            return False
        self.tabs.widget(index).resizeColumnsToContents()
        self.tabs.setCurrentIndex(index)
        return True

    def close_database(self):
        for model in self.models:
            model.clear()
        self.columns.clear()
        self.tabs.setCurrentIndex(0)
        while self.table_buttons:
            button = self.table_buttons.pop()
            self.table_controls.removeWidget(button)
            button.hide()
            button.deleteLater()
            index = self.tabs.count() - 1
            view = self.tabs.widget(index)
            self.tabs.removeTab(index)
            self.models.pop()
            view.deleteLater()
        self.db.close()
        for control in (self.names, self.columns, self.close_action):
            control.setEnabled(False)
        self.statusBar().showMessage("Выберите базу через меню «База данных»")

    def closeEvent(self, event):
        self.close_database()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherBrowser()
    window.show()
    sys.exit(app.exec_())

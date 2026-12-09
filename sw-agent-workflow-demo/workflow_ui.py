import sys

from PyQt6.QtCore import QThread, Qt, pyqtSignal
from PyQt6.QtGui import QCloseEvent, QFont
from PyQt6.QtWidgets import (
  QApplication,
  QFrame,
  QHBoxLayout,
  QLabel,
  QLineEdit,
  QMainWindow,
  QPlainTextEdit,
  QPushButton,
  QVBoxLayout,
  QWidget,
)

from workflow_runner import DEFAULT_REQUIREMENT, WorkflowError, run_workflow


STAGES = {
  "analyst_designer": "분석·설계",
  "implementer": "구현·빌드",
  "tester": "테스트·실행 확인",
  "debugger": "디버깅",
  "reviewer": "코드 리뷰",
  "deployer": "배포 준비 검토",
}
STAGE_STATES = {
  "pending": ("", "대기"),
  "running": ("", "진행 중"),
  "completed": ("✓", "완료"),
  "skipped": ("–", "생략"),
  "failed": ("!", "실패"),
}
STYLES = """
QMainWindow, QWidget#surface {
  background: #f4f6fa;
  color: #19243a;
}
QFrame#inputPanel, QFrame#stagePanel {
  background: #ffffff;
  border: 1px solid #dfe5ee;
  border-radius: 12px;
}
QLabel#title {
  font-size: 25px;
  font-weight: 700;
  color: #19243a;
}
QLabel#sectionTitle {
  font-size: 15px;
  font-weight: 700;
  color: #19243a;
}
QLabel#inputNote { color: #526079; }
QLabel#mainStatus {
  font-weight: 700;
  color: #526079;
}
QLabel#mainStatus[phase="running"] { color: #244b9b; }
QLabel#mainStatus[phase="completed"] { color: #176137; }
QLabel#mainStatus[phase="failed"] { color: #a02736; }
QLabel#marker {
  border: 1px solid #8290a6;
  border-radius: 5px;
  font-weight: 700;
  color: #526079;
}
QLabel#marker[phase="running"] {
  border-color: #315bc2;
  background: #eaf0ff;
}
QLabel#marker[phase="completed"] {
  border-color: #23814c;
  background: #23814c;
  color: white;
}
QLabel#marker[phase="failed"] {
  border-color: #b33649;
  background: #fbeef0;
  color: #a02736;
}
QLabel#stageName { color: #19243a; }
QLabel#stageState { color: #526079; }
QLabel#stageState[phase="completed"] { color: #176137; }
QLabel#stageState[phase="running"] { color: #244b9b; }
QLabel#stageState[phase="failed"] { color: #a02736; }
QLineEdit, QPlainTextEdit {
  background: #ffffff;
  color: #19243a;
  border: 1px solid #b8c3d4;
  border-radius: 6px;
  padding: 7px 9px;
}
QLineEdit:focus, QPlainTextEdit:focus { border: 1px solid #315bc2; }
QLineEdit:disabled { background: #edf0f5; color: #526079; }
QPushButton {
  background: #315bc2;
  color: #ffffff;
  border: 1px solid #315bc2;
  border-radius: 6px;
  padding: 8px 17px;
  font-weight: 700;
}
QPushButton:hover, QPushButton:focus {
  background: #244b9b;
  border-color: #244b9b;
}
QPushButton:disabled { background: #65748f; border-color: #65748f; }
"""


def set_phase(label: QLabel, phase: str) -> None:
  label.setProperty("phase", phase)
  label.style().unpolish(label)
  label.style().polish(label)


class StageRow(QWidget):
  def __init__(self, name: str) -> None:
    super().__init__()
    self.name = name
    self.marker = QLabel()
    self.marker.setObjectName("marker")
    self.marker.setAlignment(Qt.AlignmentFlag.AlignCenter)
    self.marker.setFixedSize(20, 20)
    name_label = QLabel(name)
    name_label.setObjectName("stageName")
    self.state = QLabel()
    self.state.setObjectName("stageState")
    self.state.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    layout = QHBoxLayout(self)
    layout.setContentsMargins(0, 3, 0, 3)
    layout.setSpacing(10)
    layout.addWidget(self.marker)
    layout.addWidget(name_label, 1)
    layout.addWidget(self.state)
    self.set_status("pending")

  def set_status(self, status: str) -> None:
    symbol, text = STAGE_STATES[status]
    self.marker.setText(symbol)
    self.state.setText(text)
    self.state.setAccessibleName(f"{self.name} {text}")
    set_phase(self.marker, status)
    set_phase(self.state, status)


class WorkflowThread(QThread):
  progress = pyqtSignal(str, str, str)

  def __init__(self, requirement: str, parent: QWidget) -> None:
    super().__init__(parent)
    self.requirement = requirement
    self.error_message: str | None = None

  def run(self) -> None:
    try:
      run_workflow(self.requirement, self.progress.emit)
    except WorkflowError as error:
      self.error_message = str(error) or "Codex 작업을 완료하지 못했습니다."
    except Exception as error:
      self.error_message = f"실행 중 오류가 발생했습니다. {error}"


class WorkflowWindow(QMainWindow):
  def __init__(self) -> None:
    super().__init__()
    self.thread: WorkflowThread | None = None
    self.setWindowTitle("배송비 개발 워크플로")
    self.resize(740, 665)
    self.setMinimumSize(520, 520)

    surface = QWidget()
    surface.setObjectName("surface")
    self.setCentralWidget(surface)
    layout = QVBoxLayout(surface)
    layout.setContentsMargins(24, 20, 24, 20)
    layout.setSpacing(14)
    title = QLabel("배송비 개발 워크플로")
    title.setObjectName("title")
    layout.addWidget(title)

    self.requirement = QLineEdit(DEFAULT_REQUIREMENT)
    self.requirement.setPlaceholderText("다음 요구사항을 입력하세요")
    self.requirement.setAccessibleName("요구사항")
    self.submit = QPushButton("입력")
    self.submit.clicked.connect(self.start_workflow)
    self.requirement.returnPressed.connect(self.start_workflow)
    self.requirement.textChanged.connect(self.update_submit)

    input_panel = QFrame()
    input_panel.setObjectName("inputPanel")
    input_layout = QVBoxLayout(input_panel)
    input_layout.setContentsMargins(16, 12, 16, 12)
    requirement_label = QLabel("요구사항")
    requirement_label.setBuddy(self.requirement)
    requirement_label.setObjectName("sectionTitle")
    input_layout.addWidget(requirement_label)
    input_row = QHBoxLayout()
    input_row.addWidget(self.requirement, 1)
    input_row.addWidget(self.submit)
    input_layout.addLayout(input_row)
    input_note = QLabel("입력하면 로그인된 Codex를 사용해 이 예제의 코드와 테스트를 변경합니다.")
    input_note.setObjectName("inputNote")
    input_note.setWordWrap(True)
    input_layout.addWidget(input_note)
    layout.addWidget(input_panel)

    stage_panel = QFrame()
    stage_panel.setObjectName("stagePanel")
    stage_layout = QVBoxLayout(stage_panel)
    stage_layout.setContentsMargins(16, 12, 16, 12)
    stage_layout.setSpacing(3)
    stage_header = QHBoxLayout()
    stage_heading = QLabel("진행 단계")
    stage_heading.setObjectName("sectionTitle")
    self.status = QLabel()
    self.status.setObjectName("mainStatus")
    self.set_main_status("대기", "pending")
    stage_header.addWidget(stage_heading, 1)
    stage_header.addWidget(self.status)
    stage_layout.addLayout(stage_header)
    self.stage_rows = {}
    for stage, name in STAGES.items():
      row = StageRow(name)
      row.setToolTip(stage)
      self.stage_rows[stage] = row
      stage_layout.addWidget(row)
    layout.addWidget(stage_panel)

    log_label = QLabel("실행 로그")
    log_label.setObjectName("sectionTitle")
    layout.addWidget(log_label)
    self.log = QPlainTextEdit()
    self.log.setReadOnly(True)
    self.log.setAccessibleName("실행 로그")
    self.log.setMaximumBlockCount(600)
    layout.addWidget(self.log, 1)

    self.update_submit()
    self.requirement.setFocus()

  def set_main_status(self, text: str, phase: str) -> None:
    self.status.setText(text)
    set_phase(self.status, phase)

  def update_submit(self) -> None:
    self.submit.setEnabled(self.thread is None and bool(self.requirement.text().strip()))

  def start_workflow(self) -> None:
    requirement = self.requirement.text().strip()
    if self.thread is not None or not requirement:
      return
    for row in self.stage_rows.values():
      row.set_status("pending")
    self.log.clear()
    self.set_main_status("진행 중", "running")

    thread = WorkflowThread(requirement, self)
    thread.progress.connect(self.on_progress)
    thread.finished.connect(self.finish_workflow)
    self.thread = thread
    self.requirement.setEnabled(False)
    self.update_submit()
    thread.start()

  def on_progress(self, stage: str, status: str, message: str) -> None:
    row = self.stage_rows.get(stage)
    if row is not None and status in STAGE_STATES:
      row.set_status(status)
    if message:
      prefix = f"[{row.name}] " if row is not None else ""
      self.log.appendPlainText(prefix + message)

  def finish_workflow(self) -> None:
    thread = self.thread
    if thread is None:
      return
    self.thread = None
    self.requirement.setEnabled(True)
    if thread.error_message is None:
      self.set_main_status("완료", "completed")
      self.requirement.clear()
    else:
      self.set_main_status("작업 실패", "failed")
      self.log.appendPlainText(thread.error_message)
    thread.deleteLater()
    self.update_submit()
    self.requirement.setFocus()

  def closeEvent(self, event: QCloseEvent) -> None:
    if self.thread is not None:
      self.set_main_status("작업이 끝나면 닫을 수 있습니다", "running")
      event.ignore()
      return
    super().closeEvent(event)


def main() -> int:
  app = QApplication(sys.argv)
  app.setFont(QFont("Malgun Gothic", 10))
  app.setStyleSheet(STYLES)
  window = WorkflowWindow()
  window.show()
  return app.exec()


if __name__ == "__main__":
  raise SystemExit(main())

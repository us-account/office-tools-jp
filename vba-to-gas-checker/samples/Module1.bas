Attribute VB_Name = "Module1"
Option Explicit
#If VBA7 Then
Private Declare PtrSafe Sub Sleep Lib "kernel32" (ByVal ms As LongPtr)
#End If

' 売上シートを取引先ごとに集計してメールで送る
Sub 月次集計()
    Application.ScreenUpdating = False
    On Error Resume Next
    Dim ws As Worksheet, lastRow As Long, i As Long
    Dim dict As Object
    Set dict = CreateObject("Scripting.Dictionary")
    Set ws = Worksheets("売上")
    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    For i = 2 To lastRow
        dict(ws.Cells(i, 2).Value) = dict(ws.Cells(i, 2).Value) + ws.Cells(i, 5).Value
    Next i
    ws.Cells(1, 10).Value = Format(Date, "yyyy/mm/dd")
    Worksheets("集計").Range("A1").Select
    ActiveSheet.ExportAsFixedFormat Type:=xlTypePDF, Filename:="C:\work\集計.pdf"
    Dim ol As Object
    Set ol = CreateObject("Outlook.Application")
    MsgBox "完了しました"
End Sub

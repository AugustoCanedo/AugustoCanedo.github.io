Attribute VB_Name = "ModMedicoesAlertas"
Option Explicit

' =============================================================================
' Modulo VBA - Controle de Medicoes Mensais e Alerta de Desvio (>5%)
' Autor: Augusto Rodrigues Canedo
' =============================================================================

Public Sub VerificarDesviosEMedir()
    Dim ws As Worksheet
    Dim ultLinha As Long, i As Long
    Dim previsto As Double, medido As Double, desvio As Double
    Dim alertas As String
    Dim qtdAlertas As Long

    Set ws = ThisWorkbook.Worksheets("Boletim_Medicoes")
    ultLinha = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    alertas = ""
    qtdAlertas = 0

    For i = 2 To ultLinha - 1
        previsto = Val(ws.Cells(i, 4).Value)
        medido = Val(ws.Cells(i, 5).Value)
        If previsto > 0 Then
            desvio = (medido - previsto) / previsto
            If desvio > 0.05 Then
                ws.Cells(i, 7).Interior.Color = RGB(254, 226, 226)
                ws.Cells(i, 7).Font.Color = RGB(185, 28, 28)
                ws.Cells(i, 7).Font.Bold = True
                alertas = alertas & vbCrLf & "- " & ws.Cells(i, 1).Value & " (" & ws.Cells(i, 2).Value & "): +" & Format(desvio, "0.0%")
                qtdAlertas = qtdAlertas + 1
            End If
        End If
    Next i

    If qtdAlertas > 0 Then
        MsgBox "Atencao: " & qtdAlertas & " contrato(s) com desvio acima de 5%:" & alertas, vbExclamation, "Alerta de Medicao"
    Else
        MsgBox "Todas as medicoes dentro do limite de +5% sobre o previsto.", vbInformation, "Controle de Medicoes"
    End If
End Sub

Public Sub ExportarResumoMedicaoPDF()
    Dim ws As Worksheet
    Dim caminhoPdf As String

    Set ws = ThisWorkbook.Worksheets("Boletim_Medicoes")
    caminhoPdf = ThisWorkbook.Path & Application.PathSeparator & "Resumo_Medicao_" & Format(Date, "yyyymm") & ".pdf"

    With ws.PageSetup
        .Orientation = xlLandscape
        .FitToPagesWide = 1
        .FitToPagesTall = 1
        .Zoom = False
    End With

    ws.ExportAsFixedFormat Type:=xlTypePDF, Filename:=caminhoPdf, Quality:=xlQualityStandard, OpenAfterPublish:=False
    MsgBox "Boletim de medicao exportado em PDF:" & vbCrLf & caminhoPdf, vbInformation, "Exportacao Concluida"
End Sub

Attribute VB_Name = "GerarRelatorioExecutivo"
Option Explicit

' =============================================================================
' GerarRelatorioExecutivo.bas
' Módulo VBA de produção para a pasta orcamento_curva_s_engenharia.xlsx
' Autor: Augusto Rodrigues Canedo — projeto demonstrativo de portfólio
'
' Funções:
'   1. Recalcula a pasta e atualiza os KPIs de EVM
'   2. Valida variações de custo e prazo (CPI / SPI / CV / SV)
'   3. Exporta um resumo executivo em PDF
' =============================================================================

Public Sub GerarRelatorioExecutivo()
    Dim wsDash As Worksheet
    Dim pdfPath As String
    Dim msg As String
    Dim cpi As Double
    Dim spi As Double
    Dim cv As Double
    Dim sv As Double

    On Error GoTo Falha

    Application.ScreenUpdating = False
    Application.Calculation = xlCalculationAutomatic
    Application.CalculateFull

    Set wsDash = ThisWorkbook.Worksheets("Dashboard_EVM")

    cpi = CDbl(wsDash.Range("C9").Value)
    spi = CDbl(wsDash.Range("C10").Value)
    cv = CDbl(wsDash.Range("C11").Value)
    sv = CDbl(wsDash.Range("C12").Value)

    msg = ValidarVariacoes(cpi, spi, cv, sv)
    wsDash.Range("A23").Value = "Última validação: " & Format(Now, "yyyy-mm-dd hh:mm")
    wsDash.Range("A24").Value = msg

    pdfPath = ThisWorkbook.Path & Application.PathSeparator & _
              "Relatorio_Executivo_EVM_" & Format(Now, "yyyymmdd_hhmm") & ".pdf"

    wsDash.ExportAsFixedFormat Type:=xlTypePDF, Filename:=pdfPath, Quality:=xlQualityStandard, _
        IncludeDocProperties:=True, IgnorePrintAreas:=False, OpenAfterPublish:=False

    Application.ScreenUpdating = True
    MsgBox "Relatório executivo gerado:" & vbCrLf & pdfPath & vbCrLf & vbCrLf & msg, vbInformation, "EVM"
    Exit Sub

Falha:
    Application.ScreenUpdating = True
    MsgBox "Falha ao gerar o relatório: " & Err.Description, vbCritical, "EVM"
End Sub

Public Function ValidarVariacoes(ByVal cpi As Double, ByVal spi As Double, _
                                 ByVal cv As Double, ByVal sv As Double) As String
    Dim partes As String

    If cpi >= 1 Then
        partes = "Custo: dentro do orçamento (CPI=" & Format(cpi, "0.00") & ", CV=" & Format(cv, "#,##0") & ")."
    Else
        partes = "Custo: acima do orçamento (CPI=" & Format(cpi, "0.00") & ", CV=" & Format(cv, "#,##0") & ")."
    End If

    If spi >= 1 Then
        partes = partes & " Prazo: no plano ou adiantado (SPI=" & Format(spi, "0.00") & ", SV=" & Format(sv, "#,##0") & ")."
    Else
        partes = partes & " Prazo: atraso de cronograma (SPI=" & Format(spi, "0.00") & ", SV=" & Format(sv, "#,##0") & ")."
    End If

    If cpi < 0.9 Or spi < 0.9 Then
        partes = partes & " Atenção: índice abaixo de 0,90 — revisar caminho crítico e medições."
    End If

    ValidarVariacoes = partes
End Function

Public Sub AtualizarKPIs()
    Application.CalculateFull
    ThisWorkbook.Worksheets("Dashboard_EVM").Range("A23").Value = _
        "KPIs atualizados em " & Format(Now, "yyyy-mm-dd hh:mm")
End Sub

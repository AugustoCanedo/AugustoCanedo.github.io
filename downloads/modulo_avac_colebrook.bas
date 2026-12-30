Attribute VB_Name = "ModAVAC_Hidraulica"
Option Explicit

' =============================================================================
' Módulo VBA - Cálculos Térmicos e Hidráulicos para Projetos AVAC
' Autor: Augusto Rodrigues Canedo
' Referências: ASHRAE Handbook—Fundamentals 2025 / ABNT NBR 16401-1:2024 e 16401-3:2008
' =============================================================================

Public Function FatorAtritoColebrook(ByVal Reynolds As Double, ByVal RugosidadeRel As Double) As Double
    Dim f As Double
    Dim fNovo As Double
    Dim rhs As Double
    Dim i As Integer

    If Reynolds <= 0 Then
        FatorAtritoColebrook = 0
        Exit Function
    End If

    If Reynolds < 2300 Then
        FatorAtritoColebrook = 64# / Reynolds
        Exit Function
    End If

    f = 0.02
    For i = 1 To 50
        rhs = -2# * (Log((RugosidadeRel / 3.7) + (2.51 / (Reynolds * Sqr(f)))) / Log(10#))
        fNovo = 1# / (rhs * rhs)
        If Abs(fNovo - f) < 0.00000001 Then
            FatorAtritoColebrook = fNovo
            Exit Function
        End If
        f = fNovo
    Next i

    FatorAtritoColebrook = f
End Function

Public Function PerdaCargaDarcy(ByVal VazaoLs As Double, ByVal DiamIntMm As Double, _
                                ByVal ComprimentoM As Double, Optional ByVal RugosidadeMm As Double = 0.046) As Double
    Const PI_VAL As Double = 3.14159265358979
    Const G_VAL As Double = 9.81
    Const NU_AGUA As Double = 0.000001307 ' m2/s a 10 C

    Dim qM3s As Double, dM As Double, area As Double
    Dim vel As Double, re As Double, f As Double

    If VazaoLs <= 0 Or DiamIntMm <= 0 Or ComprimentoM <= 0 Then
        PerdaCargaDarcy = 0
        Exit Function
    End If

    qM3s = VazaoLs / 1000#
    dM = DiamIntMm / 1000#
    area = PI_VAL * (dM ^ 2) / 4#
    vel = qM3s / area
    re = vel * dM / NU_AGUA
    f = FatorAtritoColebrook(re, (RugosidadeMm / 1000#) / dM)

    PerdaCargaDarcy = f * (ComprimentoM / dM) * (vel ^ 2) / (2# * G_VAL)
End Function

Public Function DiametroEquivalenteDuto(ByVal LarguraMm As Double, ByVal AlturaMm As Double) As Double
    ' Fórmula de Huebscher para dutos retangulares
    If LarguraMm <= 0 Or AlturaMm <= 0 Then
        DiametroEquivalenteDuto = 0
        Exit Function
    End If
    DiametroEquivalenteDuto = 1.3 * ((LarguraMm * AlturaMm) ^ 0.625) / ((LarguraMm + AlturaMm) ^ 0.25)
End Function

Public Function VazaoAguaGeladaLs(ByVal CargaKw As Double, Optional ByVal DeltaTC As Double = 5#) As Double
    ' Vazão em L/s considerando água a ~10 C (rho = 999.7 kg/m3, cp = 4.186 kJ/kg.K)
    If CargaKw <= 0 Or DeltaTC <= 0 Then
        VazaoAguaGeladaLs = 0
        Exit Function
    End If
    VazaoAguaGeladaLs = CargaKw / (0.9997 * 4.186 * DeltaTC)
End Function


Public Function DiametroCircularPerdaConstante(ByVal VazaoM3h As Double, _
                                               Optional ByVal PerdaAlvoPaM As Double = 0.60, _
                                               Optional ByVal RugosidadeMm As Double = 0.15) As Double
    ' Método da perda de carga constante (ASHRAE Handbook—Fundamentals 2025 / ABNT NBR 16401-1:2024): diâmetro equivalente em mm
    Const PI_VAL As Double = 3.14159265358979
    Const RHO_AR As Double = 1.185
    Const NU_AR As Double = 0.0000156
    Dim qM3s As Double, lo As Double, hi As Double, mid As Double
    Dim v As Double, re As Double, f As Double, dp As Double
    Dim i As Integer

    If VazaoM3h <= 0 Or PerdaAlvoPaM <= 0 Then
        DiametroCircularPerdaConstante = 0
        Exit Function
    End If

    qM3s = VazaoM3h / 3600#
    lo = 0.1
    hi = 2.5
    For i = 1 To 50
        mid = 0.5 * (lo + hi)
        v = qM3s / (PI_VAL * (mid ^ 2) / 4#)
        re = v * mid / NU_AR
        f = FatorAtritoColebrook(re, (RugosidadeMm / 1000#) / mid)
        dp = f * (1# / mid) * (RHO_AR * (v ^ 2)) / 2#
        If dp > PerdaAlvoPaM Then
            lo = mid
        Else
            hi = mid
        End If
    Next i
    DiametroCircularPerdaConstante = 0.5 * (lo + hi) * 1000#
End Function

Public Sub AtualizarResumoAVAC()
    Dim wsCarga As Worksheet
    Dim wsAgua As Worksheet
    Dim ultLinha As Long
    Dim cargaTR As Double
    Dim vazaoLs As Double
    Dim amtMca As Double

    Application.ScreenUpdating = False
    Set wsCarga = ThisWorkbook.Worksheets("Carga_Termica")
    Set wsAgua = ThisWorkbook.Worksheets("Rede_Agua_Gelada")

    wsCarga.Calculate
    wsAgua.Calculate

    ultLinha = wsCarga.Cells(wsCarga.Rows.Count, 1).End(xlUp).Row
    cargaTR = wsCarga.Cells(ultLinha, 14).Value
    vazaoLs = wsCarga.Cells(ultLinha, 17).Value
    amtMca = wsAgua.Cells(9, 11).Value

    Application.ScreenUpdating = True
    MsgBox "Resumo AVAC atualizado:" & vbCrLf & _
           "- Carga Térmica Total: " & Format(cargaTR, "0.0") & " TR" & vbCrLf & _
           "- Vazão de Água Gelada: " & Format(vazaoLs, "0.00") & " L/s" & vbCrLf & _
           "- AMT de Projeto: " & Format(amtMca, "0.0") & " m.c.a.", _
           vbInformation, "Dimensionamento AVAC"
End Sub

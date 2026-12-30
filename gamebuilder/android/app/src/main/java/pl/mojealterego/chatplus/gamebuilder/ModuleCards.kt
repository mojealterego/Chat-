package pl.mojealterego.chatplus.gamebuilder

import androidx.compose.runtime.Composable

@Composable
internal fun WydajnoscCard(language: String) = OperationListCard(
    tr(language, "karta.wydajnosc.tytul"),
    tr(language, "karta.wydajnosc.intro"),
    listOf(
        cardGroup(language, "karta.wydajnosc.grupa_budzety"),
        cardGroup(language, "karta.wydajnosc.grupa_termika"),
        cardGroup(language, "karta.wydajnosc.grupa_benchmark")
    )
)

@Composable
internal fun WydanieCard(language: String) = OperationListCard(
    tr(language, "karta.wydanie.tytul"),
    tr(language, "karta.wydanie.intro"),
    listOf(
        cardGroup(language, "karta.wydanie.grupa_przeszlo"),
        cardGroup(language, "karta.wydanie.grupa_czeka"),
        cardGroup(language, "karta.wydanie.grupa_przed")
    )
)

@Composable
internal fun PrywatnoscCard(language: String) = OperationListCard(
    tr(language, "karta.prywatnosc.tytul"),
    tr(language, "karta.prywatnosc.intro"),
    listOf(
        cardGroup(language, "karta.prywatnosc.grupa_sejf"),
        cardGroup(language, "karta.prywatnosc.grupa_dane"),
        cardGroup(language, "karta.prywatnosc.grupa_audyt")
    )
)

@Composable
internal fun FotoCard(language: String) = OperationListCard(
    tr(language, "karta.foto.tytul"),
    tr(language, "karta.foto.intro"),
    listOf(
        cardGroup(language, "karta.foto.grupa_presety"),
        cardGroup(language, "karta.foto.grupa_operacje"),
        cardGroup(language, "karta.foto.grupa_eksport")
    )
)

@Composable
internal fun WideoCard(language: String) = OperationListCard(
    tr(language, "karta.wideo.tytul"),
    tr(language, "karta.wideo.intro"),
    listOf(
        cardGroup(language, "karta.wideo.grupa_os"),
        cardGroup(language, "karta.wideo.grupa_napisy"),
        cardGroup(language, "karta.wideo.grupa_eksport")
    )
)

@Composable
internal fun GlosCard(language: String) = OperationListCard(
    tr(language, "karta.glos.tytul"),
    tr(language, "karta.glos.intro"),
    listOf(
        cardGroup(language, "karta.glos.grupa_tts"),
        cardGroup(language, "karta.glos.grupa_stt"),
        cardGroup(language, "karta.glos.grupa_kolejka")
    )
)

@Composable
internal fun ModeleCard(language: String) = InfoCard(
    tr(language, "karta.modele.tytul"),
    tr(language, "karta.modele.linie").lines())

@Composable
internal fun IntegracjaCard(language: String) = InfoCard(
    tr(language, "karta.integracja.tytul"),
    tr(language, "karta.integracja.linie").lines())

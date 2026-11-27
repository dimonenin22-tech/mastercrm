package com.mastercrm.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.mastercrm.MasterCrmApp
import com.mastercrm.data.local.entity.AppointmentEntity
import com.mastercrm.ui.theme.*
import kotlinx.coroutines.launch
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.UUID

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CalendarScreen() {
    val app = MasterCrmApp.instance
    val scope = rememberCoroutineScope()

    val todayKyiv = remember { LocalDate.now(ZoneId.of("Europe/Kyiv")) }
    var selectedDate by remember { mutableStateOf(LocalDate.now(ZoneId.of("Europe/Kyiv"))) }
    val dateStr = selectedDate.format(DateTimeFormatter.ISO_LOCAL_DATE)

    val appointments by app.database.appointmentDao()
        .getAppointmentsByDateFlow(dateStr)
        .collectAsState(initial = emptyList())

    val allActiveAppointments by app.database.appointmentDao()
        .getAllActiveAppointmentsFlow()
        .collectAsState(initial = emptyList())

    val datesWithAppointments = remember(allActiveAppointments) {
        allActiveAppointments
            .filter { it.status != "CANCELLED_BY_CLIENT" && it.status != "CANCELLED_BY_MASTER" }
            .map { it.date }
            .toSet()
    }

    val clients by app.database.clientDao()
        .getAllClientsFlow()
        .collectAsState(initial = emptyList())

    val services by app.database.serviceDao()
        .getActiveServicesFlow()
        .collectAsState(initial = emptyList())

    var isSyncing by remember { mutableStateOf(false) }
    var showCreateDialog by remember { mutableStateOf(false) }
    var selectedAppointmentForBrief by remember { mutableStateOf<AppointmentEntity?>(null) }
    var appointmentToComplete by remember { mutableStateOf<Triple<AppointmentEntity, String, String>?>(null) }

    val clientsMap = remember(clients) { clients.associateBy { it.id } }
    val servicesMap = remember(services) { services.associateBy { it.id } }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Розклад", fontWeight = FontWeight.Bold) },
                actions = {
                    IconButton(
                        onClick = {
                            scope.launch {
                                isSyncing = true
                                app.syncRepository.performSync(forceFullSync = true)
                                isSyncing = false
                            }
                        }
                    ) {
                        if (isSyncing) {
                            CircularProgressIndicator(modifier = Modifier.size(20.dp), strokeWidth = 2.dp)
                        } else {
                            Icon(Icons.Default.Refresh, contentDescription = "Повна синхронізація")
                        }
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background)
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = { showCreateDialog = true },
                containerColor = RosePrimary,
                contentColor = Color.White
            ) {
                Icon(Icons.Default.Add, contentDescription = "Новий запис")
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            // Day selector header (Swipe / Arrows)
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                IconButton(onClick = { selectedDate = selectedDate.minusDays(1) }) {
                    Icon(Icons.Default.ChevronLeft, contentDescription = "Попередній день")
                }

                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    modifier = Modifier.clickable { selectedDate = todayKyiv }
                ) {
                    Text(
                        text = selectedDate.format(DateTimeFormatter.ofPattern("EEEE, d MMMM")),
                        fontWeight = FontWeight.Bold,
                        fontSize = 16.sp
                    )
                    if (selectedDate == todayKyiv) {
                        Text(
                            text = "Сьогодні",
                            color = RosePrimary,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }

                IconButton(onClick = { selectedDate = selectedDate.plusDays(1) }) {
                    Icon(Icons.Default.ChevronRight, contentDescription = "Наступний день")
                }
            }

            // Горизонтальна смужка дат із крапками-індикаторами
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 4.dp),
                horizontalArrangement = Arrangement.SpaceAround
            ) {
                (-3..3).forEach { offset ->
                    val day = selectedDate.plusDays(offset.toLong())
                    val dayStr = day.format(DateTimeFormatter.ISO_LOCAL_DATE)
                    val isSelected = offset == 0
                    val hasApts = datesWithAppointments.contains(dayStr)
                    val isToday = day == todayKyiv

                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier
                            .background(
                                color = if (isSelected) RosePrimary else if (isToday) RosePrimary.copy(alpha = 0.1f) else Color.Transparent,
                                shape = RoundedCornerShape(12.dp)
                            )
                            .clickable { selectedDate = day }
                            .padding(horizontal = 10.dp, vertical = 6.dp)
                    ) {
                        Text(
                            text = day.format(DateTimeFormatter.ofPattern("EEE")),
                            fontSize = 11.sp,
                            fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Normal,
                            color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = day.dayOfMonth.toString(),
                            fontSize = 15.sp,
                            fontWeight = FontWeight.Bold,
                            color = if (isSelected) Color.White else MaterialTheme.colorScheme.onSurface
                        )
                        if (hasApts) {
                            Text(text = "●", fontSize = 8.sp, color = if (isSelected) Color.White else RosePrimary)
                        } else {
                            Spacer(modifier = Modifier.height(10.dp))
                        }
                    }
                }
            }

            Divider(color = DividerColor)

            if (appointments.isEmpty()) {
                val todayStr = todayKyiv.format(DateTimeFormatter.ISO_LOCAL_DATE)
                val upcomingApts = remember(allActiveAppointments, dateStr, todayStr) {
                    allActiveAppointments
                        .filter { !it.deleted && it.status != "CANCELLED_BY_CLIENT" && it.status != "CANCELLED_BY_MASTER" && it.date >= todayStr }
                        .take(5)
                }
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp),
                    contentAlignment = Alignment.TopCenter
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(16.dp),
                        modifier = Modifier.fillMaxWidth().padding(top = 16.dp)
                    ) {
                        Text(
                            text = "На обрану дату ($dateStr) записів немає.",
                            color = Color.Gray,
                            textAlign = androidx.compose.ui.text.style.TextAlign.Center
                        )
                        if (upcomingApts.isNotEmpty()) {
                            Text(
                                text = "Найближчі активні записи:",
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 15.sp,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                            upcomingApts.forEach { upcoming ->
                                Card(
                                    colors = CardDefaults.cardColors(containerColor = SurfaceCard),
                                    border = BorderStroke(1.dp, DividerColor),
                                    elevation = CardDefaults.cardElevation(defaultElevation = 0.dp),
                                    shape = RoundedCornerShape(12.dp),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable {
                                            try { selectedDate = LocalDate.parse(upcoming.date) } catch (_: Exception) {}
                                        }
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp).fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Column {
                                            Text(
                                                text = "${upcoming.date} о ${upcoming.startTime}",
                                                fontWeight = FontWeight.SemiBold,
                                                color = RosePrimary,
                                                style = TextStyle(fontFeatureSettings = "tnum")
                                            )
                                            Text(text = "Послуга: ${servicesMap[upcoming.serviceId]?.title ?: "Манікюр"}", fontSize = 13.sp)
                                            Text(text = "Клієнт: ${clientsMap[upcoming.clientId]?.firstName ?: "Клієнт"}", fontSize = 12.sp, color = TextSecondary)
                                        }
                                        OutlinedButton(
                                            onClick = { try { selectedDate = LocalDate.parse(upcoming.date) } catch (_: Exception) {} }
                                        ) {
                                            Text("Перейти", fontSize = 12.sp)
                                        }
                                    }
                                }
                            }
                        }
                        OutlinedButton(
                            onClick = {
                                scope.launch {
                                    isSyncing = true
                                    app.syncRepository.performSync(forceFullSync = true)
                                    isSyncing = false
                                }
                            }
                        ) {
                            Icon(Icons.Default.Refresh, contentDescription = null, modifier = Modifier.size(16.dp))
                            Spacer(Modifier.width(8.dp))
                            Text("Повна синхронізація з сервером")
                        }
                    }
                }
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(start = 16.dp, top = 8.dp, end = 16.dp, bottom = 120.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    items(appointments, key = { it.id }) { apt ->
                        val client = clientsMap[apt.clientId]
                        val service = servicesMap[apt.serviceId]

                        AppointmentCard(
                            appointment = apt,
                            clientName = client?.firstName ?: "Клієнт",
                            clientPhone = client?.phone ?: "",
                            serviceTitle = service?.title ?: "Послуга",
                            onStatusChange = { newStatus ->
                                scope.launch {
                                    // 1. Optimistic update in Room
                                    val updatedApt = apt.copy(status = newStatus)
                                    app.database.appointmentDao().insertOrUpdate(updatedApt)

                                    // 2. Queue mutation
                                    app.syncRepository.queueMutation(
                                        action = "appointment_update_status",
                                        payload = mapOf(
                                            "appointment_id" to apt.id,
                                            "status" to newStatus
                                        )
                                    )
                                }
                            },
                            onCompleteRequest = {
                                appointmentToComplete = Triple(
                                    apt,
                                    client?.firstName ?: "Клієнт",
                                    service?.title ?: "Послуга"
                                )
                            },
                            onOpenBrief = {
                                selectedAppointmentForBrief = apt
                            }
                        )
                    }
                }
            }
        }
    }

    // Dialog for Manual Appointment Creation
    if (showCreateDialog) {
        CreateAppointmentDialog(
            selectedDate = dateStr,
            services = services,
            existingAppointments = appointments,
            onDismiss = { showCreateDialog = false },
            onConfirm = { clientName, clientPhone, srvId, startTime, price ->
                scope.launch {
                    val aptId = UUID.randomUUID().toString()
                    val masterId = app.authRepository.getMasterId() ?: "m-01"
                    val selectedSrv = services.firstOrNull { it.id == srvId }
                    val durationMin = selectedSrv?.durationMinutes ?: 60
                    val endT = try {
                        val parts = startTime.split(":")
                        val totalM = parts[0].toInt() * 60 + parts[1].toInt() + durationMin
                        String.format("%02d:%02d", (totalM / 60) % 24, totalM % 60)
                    } catch (e: Exception) { startTime }

                    // Optimistic local appointment
                    val newEntity = AppointmentEntity(
                        id = aptId,
                        masterId = masterId,
                        clientId = "",
                        serviceId = srvId,
                        date = dateStr,
                        startTime = startTime,
                        endTime = endT,
                        status = "CONFIRMED",
                        totalPrice = price,
                        depositAmount = 0.0,
                        isDepositPaid = false,
                        cancellationReason = "",
                        deleted = false,
                        version = 1,
                        updatedAt = ""
                    )
                    app.database.appointmentDao().insertOrUpdate(newEntity)
                    showCreateDialog = false

                    // Queue mutation to backend and sync client resolution
                    app.syncRepository.queueMutation(
                        action = "appointment_create",
                        payload = mapOf(
                            "id" to aptId,
                            "master_id" to masterId,
                            "service_id" to srvId,
                            "client_name" to clientName,
                            "client_phone" to clientPhone,
                            "date" to dateStr,
                            "start_time" to startTime,
                            "end_time" to endT,
                            "total_price" to price,
                            "status" to "CONFIRMED"
                        )
                    )
                    app.syncRepository.performSync()
                }
            }
        )
    }

    // Dialog for VisitBrief
    selectedAppointmentForBrief?.let { apt ->
        VisitBriefDialog(
            appointmentId = apt.id,
            clientId = apt.clientId,
            onDismiss = { selectedAppointmentForBrief = null },
            onSaved = { selectedAppointmentForBrief = null }
        )
    }

    // Confirmation Dialog before completing appointment
    appointmentToComplete?.let { (apt, cName, sTitle) ->
        AlertDialog(
            onDismissRequest = { appointmentToComplete = null },
            title = { Text("Завершити візит клієнта?") },
            text = {
                Text("Ви дійсно виконали роботу для клієнта $cName ($sTitle)? Цю дію можна виконати лише 1 раз. Одразу після підтвердження відкриється анкета-дебриф по стану нігтів клієнта.")
            },
            confirmButton = {
                Button(
                    onClick = {
                        scope.launch {
                            val updatedApt = apt.copy(status = "COMPLETED")
                            app.database.appointmentDao().insertOrUpdate(updatedApt)
                            app.syncRepository.queueMutation(
                                action = "appointment_update_status",
                                payload = mapOf(
                                    "appointment_id" to apt.id,
                                    "status" to "COMPLETED"
                                )
                            )
                            val targetApt = apt
                            appointmentToComplete = null
                            selectedAppointmentForBrief = targetApt
                        }
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = StatusCompleted)
                ) {
                    Text("Так, виконано і заповнити бриф")
                }
            },
            dismissButton = {
                TextButton(onClick = { appointmentToComplete = null }) {
                    Text("Скасувати")
                }
            }
        )
    }
}

@Composable
fun AppointmentCard(
    appointment: AppointmentEntity,
    clientName: String,
    clientPhone: String,
    serviceTitle: String,
    onStatusChange: (String) -> Unit,
    onCompleteRequest: () -> Unit,
    onOpenBrief: () -> Unit
) {
    var showReceiptDialog by remember { mutableStateOf(false) }
    val statusColor = when (appointment.status) {
        "CONFIRMED" -> StatusConfirmed
        "COMPLETED" -> StatusCompleted
        "CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER" -> StatusCancelled
        else -> StatusPending
    }

    val statusLabel = when (appointment.status) {
        "CONFIRMED" -> "Підтверджено"
        "COMPLETED" -> "Виконано"
        "CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER" -> "Скасовано"
        else -> "Очікує"
    }

    Card(
        shape = RoundedCornerShape(14.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = BorderStroke(1.dp, DividerColor),
        elevation = CardDefaults.cardElevation(defaultElevation = 0.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "${appointment.startTime} - ${appointment.endTime}",
                    fontWeight = FontWeight.SemiBold,
                    fontSize = 16.sp,
                    style = TextStyle(fontFeatureSettings = "tnum")
                )
                Box(
                    modifier = Modifier
                        .background(statusColor.copy(alpha = 0.12f), RoundedCornerShape(8.dp))
                        .padding(horizontal = 8.dp, vertical = 4.dp)
                ) {
                    Text(
                        text = statusLabel,
                        color = statusColor,
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 11.sp
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            Text(text = serviceTitle, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
            Text(text = "$clientName ($clientPhone)", color = TextSecondary, fontSize = 13.sp)
            Text(
                text = "${appointment.totalPrice.toInt()} грн",
                fontWeight = FontWeight.SemiBold,
                color = RosePrimary,
                fontSize = 14.sp,
                style = TextStyle(fontFeatureSettings = "tnum")
            )

            if (!appointment.receiptPhotoUrl.isNullOrBlank()) {
                Spacer(modifier = Modifier.height(8.dp))
                OutlinedButton(
                    onClick = { showReceiptDialog = true },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(10.dp),
                    colors = ButtonDefaults.outlinedButtonColors(contentColor = StatusCompleted)
                ) {
                    Icon(Icons.Rounded.ReceiptLong, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(
                        "Переглянути чек оплати (${appointment.depositAmount.toInt()} грн)",
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 13.sp
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))
            HorizontalDivider(color = DividerColor)
            Spacer(modifier = Modifier.height(8.dp))

            // Action Buttons
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                when (appointment.status) {
                    "PENDING" -> {
                        TextButton(onClick = onOpenBrief) {
                            Icon(Icons.Rounded.EditNote, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Бриф", fontSize = 13.sp)
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            FilledTonalButton(
                                onClick = { onStatusChange("CONFIRMED") },
                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                            ) {
                                Icon(Icons.Rounded.Check, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(modifier = Modifier.width(4.dp))
                                Text("Підтвердити", fontSize = 12.sp)
                            }
                            OutlinedButton(
                                onClick = { onStatusChange("CANCELLED_BY_MASTER") },
                                contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp)
                            ) {
                                Text("Відхилити", fontSize = 12.sp, color = StatusCancelled)
                            }
                        }
                    }
                    "CONFIRMED" -> {
                        TextButton(onClick = onOpenBrief) {
                            Icon(Icons.Rounded.EditNote, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Бриф", fontSize = 13.sp)
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(
                                onClick = onCompleteRequest,
                                colors = ButtonDefaults.buttonColors(containerColor = StatusCompleted),
                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                            ) {
                                Icon(Icons.Rounded.TaskAlt, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(modifier = Modifier.width(4.dp))
                                Text("Виконано", fontSize = 12.sp)
                            }
                            IconButton(onClick = { onStatusChange("CANCELLED_BY_MASTER") }) {
                                Icon(Icons.Rounded.Cancel, contentDescription = "Скасувати", tint = StatusCancelled)
                            }
                        }
                    }
                    "COMPLETED" -> {
                        Surface(
                            color = StatusCompleted.copy(alpha = 0.12f),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text(
                                "Роботу виконано",
                                color = StatusCompleted,
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 12.sp,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp)
                            )
                        }
                        FilledTonalButton(
                            onClick = onOpenBrief,
                            contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                        ) {
                            Icon(Icons.Rounded.EditNote, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Редагувати бриф", fontSize = 12.sp)
                        }
                    }
                    else -> {
                        Surface(
                            color = StatusCancelled.copy(alpha = 0.12f),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text(
                                "Скасовано",
                                color = StatusCancelled,
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 12.sp,
                                modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                            )
                        }
                        TextButton(onClick = onOpenBrief) {
                            Icon(Icons.Rounded.EditNote, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("Бриф", fontSize = 13.sp)
                        }
                    }
                }
            }
        }
    }

    if (showReceiptDialog && !appointment.receiptPhotoUrl.isNullOrBlank()) {
        val receiptBmp = remember(appointment.receiptPhotoUrl) {
            decodeBase64ToBitmap(appointment.receiptPhotoUrl)
        }
        AlertDialog(
            onDismissRequest = { showReceiptDialog = false },
            title = { Text("Чек про оплату завдатку (${appointment.depositAmount.toInt()} ₴)", fontWeight = FontWeight.Bold) },
            text = {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(max = 420.dp),
                    contentAlignment = Alignment.Center
                ) {
                    if (receiptBmp != null) {
                        androidx.compose.foundation.Image(
                            bitmap = receiptBmp.asImageBitmap(),
                            contentDescription = "Чек оплати",
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(12.dp)),
                            contentScale = ContentScale.Fit
                        )
                    } else {
                        Text("Не вдалося відобразити зображення чека", color = Color.Gray)
                    }
                }
            },
            confirmButton = {
                Button(onClick = { showReceiptDialog = false }) {
                    Text("Закрити")
                }
            }
        )
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CreateAppointmentDialog(
    selectedDate: String,
    services: List<com.mastercrm.data.local.entity.ServiceEntity>,
    existingAppointments: List<AppointmentEntity> = emptyList(),
    onDismiss: () -> Unit,
    onConfirm: (name: String, phone: String, srvId: String, time: String, price: Double) -> Unit
) {
    val todayStr = remember { java.time.LocalDate.now().toString() }
    val initialTime = remember(selectedDate) {
        if (selectedDate == todayStr) {
            val now = java.time.LocalTime.now()
            val nextHour = (now.hour + 1).coerceAtMost(20)
            String.format("%02d:00", nextHour)
        } else {
            "10:00"
        }
    }
    var name by remember { mutableStateOf("") }
    var phone by remember { mutableStateOf("") }
    var time by remember(selectedDate) { mutableStateOf(initialTime) }
    var selectedServiceId by remember { mutableStateOf(services.firstOrNull()?.id ?: "") }
    var priceText by remember { mutableStateOf(services.firstOrNull()?.price?.toInt()?.toString() ?: "500") }
    var serviceMenuExpanded by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    val currentService = services.firstOrNull { it.id == selectedServiceId }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новий запис ($selectedDate)") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                ExposedDropdownMenuBox(
                    expanded = serviceMenuExpanded,
                    onExpandedChange = { serviceMenuExpanded = !serviceMenuExpanded }
                ) {
                    OutlinedTextField(
                        value = currentService?.let { "${it.title} (${it.price.toInt()} грн)" } ?: "Оберіть послугу",
                        onValueChange = {},
                        readOnly = true,
                        label = { Text("Послуга") },
                        trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = serviceMenuExpanded) },
                        modifier = Modifier.fillMaxWidth().menuAnchor()
                    )
                    ExposedDropdownMenu(
                        expanded = serviceMenuExpanded,
                        onDismissRequest = { serviceMenuExpanded = false }
                    ) {
                        services.forEach { srv ->
                            DropdownMenuItem(
                                text = { Text("${srv.title} (${srv.price.toInt()} грн, ${srv.durationMinutes} хв)") },
                                onClick = {
                                    selectedServiceId = srv.id
                                    priceText = srv.price.toInt().toString()
                                    serviceMenuExpanded = false
                                }
                            )
                        }
                    }
                }

                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    label = { Text("Ім'я клієнта") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = phone,
                    onValueChange = { phone = it },
                    label = { Text("Телефон (+380...)") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = time,
                    onValueChange = { time = it },
                    label = { Text("Час початку (HH:MM)") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = priceText,
                    onValueChange = { priceText = it },
                    label = { Text("Вартість (грн)") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                if (!errorMessage.isNullOrBlank()) {
                    Text(errorMessage!!, color = MaterialTheme.colorScheme.error, fontSize = 12.sp)
                }
            }
        },
        confirmButton = {
            Button(
                onClick = {
                    val trimmedName = name.trim()
                    val cleanDigits = phone.replace(Regex("[^0-9]"), "")
                    val trimmedTime = time.trim()
                    if (trimmedName.isEmpty()) {
                        errorMessage = "Введіть ім'я клієнта"
                        return@Button
                    }
                    if (cleanDigits.length < 9) {
                        errorMessage = "Введіть коректний номер телефону"
                        return@Button
                    }
                    if (!Regex("^([01]?\\d|2[0-3]):[0-5]\\d$").matches(trimmedTime)) {
                        errorMessage = "Вкажіть час у форматі ГГ:ХХ (напр. 10:30)"
                        return@Button
                    }
                    val p = priceText.toDoubleOrNull()
                    if (p == null || p <= 0.0) {
                        errorMessage = "Вкажіть коректну вартість"
                        return@Button
                    }
                    val timeParts = trimmedTime.split(":")
                    val enteredMin = (timeParts[0].toIntOrNull() ?: 0) * 60 + (timeParts[1].toIntOrNull() ?: 0)
                    if (selectedDate == todayStr) {
                        val now = java.time.LocalTime.now()
                        if (enteredMin < (now.hour * 60 + now.minute)) {
                            errorMessage = "Обраний час вже минув сьогодні!"
                            return@Button
                        }
                    }
                    val durWithBuf = (currentService?.durationMinutes ?: 60) + (currentService?.bufferMinutes ?: 0)
                    val slotEnd = enteredMin + durWithBuf
                    val hasConflict = existingAppointments.any { ex ->
                        if (ex.deleted || ex.status == "CANCELLED_BY_CLIENT" || ex.status == "CANCELLED_BY_MASTER") {
                            false
                        } else {
                            val sp = ex.startTime.split(":")
                            val ep = ex.endTime.split(":")
                            if (sp.size == 2 && ep.size == 2) {
                                val exS = (sp[0].toIntOrNull() ?: 0) * 60 + (sp[1].toIntOrNull() ?: 0)
                                val exE = (ep[0].toIntOrNull() ?: 0) * 60 + (ep[1].toIntOrNull() ?: 0)
                                enteredMin < exE && slotEnd > exS
                            } else false
                        }
                    }
                    if (hasConflict) {
                        errorMessage = "Цей час перетинається з іншим записом у розкладі"
                        return@Button
                    }
                    onConfirm(trimmedName, phone.trim(), selectedServiceId, String.format("%02d:%02d", timeParts[0].toInt(), timeParts[1].toInt()), p)
                },
                colors = ButtonDefaults.buttonColors(containerColor = RosePrimary)
            ) {
                Text("Створити")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Скасувати") }
        }
    )
}


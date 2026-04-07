def get_extract_query():
    return """
    DECLARE @StartDate DATE = '2026-04-04', @EndDate DATE = GETDATE();

    SELECT 
        Circuit = PlantDescription, 
        EventID, 
        PlantID, 
        Plant = PlantTypeDescription,
        PlantGroup = PlantGroupDescription, 
        [Date] = ProductionDate,             -- Ajustado para bater com o destino
        Shift = ShiftDescription, 
        StartTime = EventStart,           -- Ajustado para bater com o destino
        EndTime = EventEnd,               -- Ajustado para bater com o destino
        Duration = EventDuration / 60.0,
        [Description] = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'Power Outage as result of bad weather conditions' 
            ELSE EventDescription END,
        ReasonCode = Code, 
        ReasonDescription = CodeDescription, 
        Discipline = DisciplineDescription,
        CategoryCode = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'EDMO' ELSE CodeGroup END,
        CategoryDescription = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'EDM Outage and desanding' ELSE CodeGroupDescription END,
        AssetTypeCode = CASE 
            WHEN EquipmentCodeMissing = 1 THEN '???' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentTypeCode END,
        AssetTypeDescription = CASE 
            WHEN EquipmentCodeMissing = 1 THEN 'Unknown' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentTypeDescription END,
        AssetCode = CASE 
            WHEN EquipmentCodeMissing = 1 THEN '???' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentCode END,
        AssetDescription = CASE 
            WHEN EquipmentCodeMissing = 1 THEN 'Unknown' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentDescription END,
        ClassificationCode = ClassificationCode, 
        Classification = ClassificationDescription
    FROM dbo.EventsMaster(@StartDate, @EndDate, '55,54', '', '', '')
    WHERE PlantImpact <> 0
    """

def transform_data(df):
    # Garante que não há colunas extras que não existem no destino
    return df
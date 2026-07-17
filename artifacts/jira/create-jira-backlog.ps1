param(
    [switch]$ProbeOnly
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$envFile = Join-Path $repoRoot '.github\env\api-jira.env'
$epicsFile = Join-Path $PSScriptRoot 'epics.md'
$featuresFile = Join-Path $PSScriptRoot 'features.md'
$storiesFile = Join-Path $PSScriptRoot 'user-stories.md'
$acceptanceFile = Join-Path $PSScriptRoot 'acceptance-criteria.md'
$reportFile = Join-Path $PSScriptRoot 'jira-creation-report.md'

function Get-EnvMap {
    param([string]$Path)

    $map = @{}
    if (Test-Path $Path) {
        foreach ($line in Get-Content $Path) {
            if ($line -match '^(?<key>[A-Z0-9_]+)=(?<value>.*)$') {
                $map[$matches.key] = $matches.value.Trim()
            }
        }
    }

    foreach ($name in @('JIRA_BASE_URL', 'JIRA_EMAIL', 'JIRA_API_TOKEN', 'JIRA_PROJECT_KEY')) {
        if (-not [string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($name))) {
            $map[$name] = [Environment]::GetEnvironmentVariable($name)
        }
    }

    return $map
}

function Get-BasicHeaders {
    param([hashtable]$EnvMap)

    $pair = '{0}:{1}' -f $EnvMap.JIRA_EMAIL, $EnvMap.JIRA_API_TOKEN
    $basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pair))
    return @{
        Authorization = "Basic $basic"
        Accept = 'application/json'
        'Content-Type' = 'application/json'
    }
}

function Convert-PriorityName {
    param([string]$Priority)

    switch ($Priority.Trim()) {
        'Critical' { return 'Highest' }
        'High' { return 'High' }
        'Medium' { return 'Medium' }
        'Low' { return 'Low' }
        default { return 'Medium' }
    }
}

function New-AdfText {
    param([string[]]$Lines)

    $content = @()
    foreach ($line in $Lines) {
        if ([string]::IsNullOrWhiteSpace($line)) {
            $content += @{ type = 'paragraph'; content = @() }
        }
        else {
            $content += @{
                type = 'paragraph'
                content = @(
                    @{
                        type = 'text'
                        text = $line
                    }
                )
            }
        }
    }

    return @{
        type = 'doc'
        version = 1
        content = $content
    }
}

function Convert-TableLineToObject {
    param(
        [string[]]$Headers,
        [string]$Line
    )

    $parts = $Line.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() }
    $obj = [ordered]@{}
    for ($index = 0; $index -lt $Headers.Count; $index++) {
        $obj[$Headers[$index]] = if ($index -lt $parts.Count) { $parts[$index] } else { '' }
    }
    return [pscustomobject]$obj
}

function Get-Epics {
    param([string]$Path)

    $lines = Get-Content $Path
    $headerLine = ($lines | Where-Object { $_ -match '^\| Epic ID \|' } | Select-Object -First 1)
    $start = [Array]::IndexOf($lines, $headerLine)
    $headers = $headerLine.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() }
    $items = @()
    for ($index = $start + 2; $index -lt $lines.Count; $index++) {
        $line = $lines[$index]
        if (-not $line.StartsWith('|')) { break }
        $row = Convert-TableLineToObject -Headers $headers -Line $line
        $items += [pscustomobject]@{
            EpicId = $row.'Epic ID'
            EpicName = $row.'Epic Name'
            Purpose = $row.Purpose
            Priority = $row.Priority
            FRRefs = $row.'FR Refs'
            NFRRefs = $row.'NFR Refs'
            BRRefs = $row.'BR Refs'
        }
    }
    return $items
}

function Get-Features {
    param([string]$Path)

    $lines = Get-Content $Path
    $currentEpic = $null
    $headers = $null
    $items = @()

    for ($index = 0; $index -lt $lines.Count; $index++) {
        $line = $lines[$index]
        if ($line -match '^## (EPIC-\d+) ') {
            $currentEpic = $matches[1]
            $headers = $null
            continue
        }

        if ($line -match '^\| Feature ID \|') {
            $headers = $line.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() }
            $index += 1
            continue
        }

        if ($currentEpic -and $headers -and $line.StartsWith('|')) {
            $row = Convert-TableLineToObject -Headers $headers -Line $line
            $items += [pscustomobject]@{
                EpicId = $currentEpic
                FeatureId = $row.'Feature ID'
                FeatureName = $row.'Feature Name'
                Purpose = $row.Purpose
                Priority = $row.Priority
                FRRefs = $row.'FR Refs'
                BRRefs = $row.'BR Refs'
                NFRNotes = $row.'NFR Notes'
            }
        }
    }

    return $items
}

function Get-Stories {
    param([string]$Path)

    $lines = Get-Content $Path
    $currentFeature = $null
    $headers = $null
    $items = @()

    for ($index = 0; $index -lt $lines.Count; $index++) {
        $line = $lines[$index]
        if ($line -match '^## (FEAT-\d+) ') {
            $currentFeature = $matches[1]
            $headers = $null
            continue
        }

        if ($line -match '^\| Story ID \|') {
            $headers = $line.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() }
            $index += 1
            continue
        }

        if ($currentFeature -and $headers -and $line.StartsWith('|')) {
            $row = Convert-TableLineToObject -Headers $headers -Line $line
            $items += [pscustomobject]@{
                FeatureId = $currentFeature
                StoryId = $row.'Story ID'
                Title = $row.Title
                Role = $row.Role
                BusinessValue = $row.'Business Value'
                Priority = $row.Priority
                MappedRefs = $row.'Mapped Refs'
            }
        }
    }

    return $items
}

function Get-AcceptanceCriteriaMap {
    param([string]$Path)

    $lines = Get-Content $Path
    $map = @{}
    $currentStoryId = $null
    $buffer = @()

    foreach ($line in $lines) {
        if ($line -match '^\*\*(AC-\d+) - (US-\d+)\*\*$') {
            if ($currentStoryId) {
                $map[$currentStoryId] = @($buffer)
            }
            $currentStoryId = $matches[2]
            $buffer = @($matches[1])
            continue
        }

        if ($currentStoryId) {
            if ([string]::IsNullOrWhiteSpace($line)) {
                $map[$currentStoryId] = @($buffer)
                $currentStoryId = $null
                $buffer = @()
            }
            else {
                $buffer += $line.Trim()
            }
        }
    }

    if ($currentStoryId) {
        $map[$currentStoryId] = @($buffer)
    }

    return $map
}

function Get-ExistingIssueMap {
    param(
        [string]$BaseUrl,
        [hashtable]$Headers,
        [string]$ProjectKey
    )

    $jql = [uri]::EscapeDataString("project = $ProjectKey AND labels = hms-backlog-import ORDER BY created ASC")
    $uri = "$BaseUrl/rest/api/3/search/jql?jql=$jql&maxResults=200&fields=summary,labels,parent,issuetype"
    $result = Invoke-RestMethod -Uri $uri -Headers $Headers -Method Get
    $map = @{}

    foreach ($issue in $result.issues) {
        $idLabel = @($issue.fields.labels | Where-Object { $_ -match '^(epic|feature|story)-id-' } | Select-Object -First 1)
        if ($idLabel.Count -gt 0) {
            $map[$idLabel[0]] = $issue.key
        }
    }

    return $map
}

function New-IssuePayload {
    param(
        [string]$ProjectKey,
        [string]$IssueType,
        [string]$Summary,
        [string]$Priority,
        [string[]]$Labels,
        [object]$Description,
        [string]$ParentKey
    )

    $fields = [ordered]@{
        project = @{ key = $ProjectKey }
        issuetype = @{ name = $IssueType }
        summary = $Summary
        priority = @{ name = (Convert-PriorityName -Priority $Priority) }
        labels = $Labels
        description = $Description
    }

    if ($ParentKey) {
        $fields.parent = @{ key = $ParentKey }
    }

    return @{ fields = $fields }
}

function New-JiraIssue {
    param(
        [string]$BaseUrl,
        [hashtable]$Headers,
        [hashtable]$ExistingMap,
        [string]$IdLabel,
        [hashtable]$Payload
    )

    if ($ExistingMap.ContainsKey($IdLabel)) {
        return [pscustomobject]@{ key = $ExistingMap[$IdLabel]; created = $false }
    }

    $response = Invoke-RestMethod -Uri ($BaseUrl + '/rest/api/3/issue') -Headers $Headers -Method Post -Body ($Payload | ConvertTo-Json -Depth 20)
    $ExistingMap[$IdLabel] = $response.key
    return [pscustomobject]@{ key = $response.key; created = $true }
}

$envMap = Get-EnvMap -Path $envFile
$requiredKeys = @('JIRA_BASE_URL', 'JIRA_EMAIL', 'JIRA_API_TOKEN', 'JIRA_PROJECT_KEY')
foreach ($requiredKey in $requiredKeys) {
    if (-not $envMap.ContainsKey($requiredKey) -or [string]::IsNullOrWhiteSpace($envMap[$requiredKey])) {
        throw "Missing Jira configuration value: $requiredKey"
    }
}

$baseUrl = $envMap.JIRA_BASE_URL.TrimEnd('/')
$headers = Get-BasicHeaders -EnvMap $envMap

$null = Invoke-RestMethod -Uri ($baseUrl + '/rest/api/3/myself') -Headers $headers -Method Get

$epics = Get-Epics -Path $epicsFile
$features = Get-Features -Path $featuresFile
$stories = Get-Stories -Path $storiesFile
$acceptanceMap = Get-AcceptanceCriteriaMap -Path $acceptanceFile
$existingMap = Get-ExistingIssueMap -BaseUrl $baseUrl -Headers $headers -ProjectKey $envMap.JIRA_PROJECT_KEY

$created = New-Object System.Collections.Generic.List[object]
$epicKeys = @{}
$featureKeys = @{}

$epicsToCreate = if ($ProbeOnly) { @($epics | Select-Object -First 1) } else { $epics }

foreach ($epic in $epicsToCreate) {
    $payload = New-IssuePayload -ProjectKey $envMap.JIRA_PROJECT_KEY -IssueType 'Workstream' -Summary ("{0} {1}" -f $epic.EpicId, $epic.EpicName) -Priority $epic.Priority -Labels @('hms-backlog-import', 'backlog-epic', ('epic-id-' + $epic.EpicId.ToLower())) -Description (New-AdfText -Lines @(
        "Backlog level: Epic",
        "Original ID: $($epic.EpicId)",
        "Purpose: $($epic.Purpose)",
        "Priority: $($epic.Priority)",
        "FR Refs: $($epic.FRRefs)",
        "NFR Refs: $($epic.NFRRefs)",
        "BR Refs: $($epic.BRRefs)"
    ))
    $result = New-JiraIssue -BaseUrl $baseUrl -Headers $headers -ExistingMap $existingMap -IdLabel ('epic-id-' + $epic.EpicId.ToLower()) -Payload $payload
    $epicKeys[$epic.EpicId] = $result.key
    $created.Add([pscustomobject]@{ Level = 'Epic'; Id = $epic.EpicId; Key = $result.key; Created = $result.created; Parent = '' })
}

$featuresToCreate = if ($ProbeOnly) {
    @($features | Where-Object { $_.EpicId -eq $epicsToCreate[0].EpicId } | Select-Object -First 1)
}
else {
    $features
}

foreach ($feature in $featuresToCreate) {
    if (-not $epicKeys.ContainsKey($feature.EpicId)) {
        $epicLabel = 'epic-id-' + $feature.EpicId.ToLower()
        if ($existingMap.ContainsKey($epicLabel)) {
            $epicKeys[$feature.EpicId] = $existingMap[$epicLabel]
        }
        else {
            throw "Missing parent epic key for $($feature.FeatureId)"
        }
    }

    $payload = New-IssuePayload -ProjectKey $envMap.JIRA_PROJECT_KEY -IssueType 'Task' -Summary ("{0} {1}" -f $feature.FeatureId, $feature.FeatureName) -Priority $feature.Priority -Labels @('hms-backlog-import', 'backlog-feature', ('feature-id-' + $feature.FeatureId.ToLower()), ('parent-epic-' + $feature.EpicId.ToLower())) -ParentKey $epicKeys[$feature.EpicId] -Description (New-AdfText -Lines @(
        "Backlog level: Feature",
        "Original ID: $($feature.FeatureId)",
        "Parent Epic: $($feature.EpicId)",
        "Purpose: $($feature.Purpose)",
        "Priority: $($feature.Priority)",
        "FR Refs: $($feature.FRRefs)",
        "BR Refs: $($feature.BRRefs)",
        "NFR Notes: $($feature.NFRNotes)"
    ))
    $result = New-JiraIssue -BaseUrl $baseUrl -Headers $headers -ExistingMap $existingMap -IdLabel ('feature-id-' + $feature.FeatureId.ToLower()) -Payload $payload
    $featureKeys[$feature.FeatureId] = $result.key
    $created.Add([pscustomobject]@{ Level = 'Feature'; Id = $feature.FeatureId; Key = $result.key; Created = $result.created; Parent = $epicKeys[$feature.EpicId] })
}

$storiesToCreate = if ($ProbeOnly) {
    @($stories | Where-Object { $_.FeatureId -eq $featuresToCreate[0].FeatureId } | Select-Object -First 1)
}
else {
    $stories
}

foreach ($story in $storiesToCreate) {
    if (-not $featureKeys.ContainsKey($story.FeatureId)) {
        $featureLabel = 'feature-id-' + $story.FeatureId.ToLower()
        if ($existingMap.ContainsKey($featureLabel)) {
            $featureKeys[$story.FeatureId] = $existingMap[$featureLabel]
        }
        else {
            throw "Missing parent feature key for $($story.StoryId)"
        }
    }

    $acceptance = if ($acceptanceMap.ContainsKey($story.StoryId)) { $acceptanceMap[$story.StoryId] } else { @('No acceptance criteria found in artifact.') }
    $payload = New-IssuePayload -ProjectKey $envMap.JIRA_PROJECT_KEY -IssueType 'Sub-task' -Summary ("{0} {1}" -f $story.StoryId, $story.Title) -Priority $story.Priority -Labels @('hms-backlog-import', 'backlog-story', ('story-id-' + $story.StoryId.ToLower()), ('parent-feature-' + $story.FeatureId.ToLower())) -ParentKey $featureKeys[$story.FeatureId] -Description (New-AdfText -Lines (@(
        "Backlog level: User Story",
        "Original ID: $($story.StoryId)",
        "Parent Feature: $($story.FeatureId)",
        "Role: $($story.Role)",
        "Business Value: $($story.BusinessValue)",
        "Priority: $($story.Priority)",
        "Mapped Refs: $($story.MappedRefs)",
        '',
        'Acceptance Criteria:'
    ) + $acceptance))
    $result = New-JiraIssue -BaseUrl $baseUrl -Headers $headers -ExistingMap $existingMap -IdLabel ('story-id-' + $story.StoryId.ToLower()) -Payload $payload
    $created.Add([pscustomobject]@{ Level = 'Story'; Id = $story.StoryId; Key = $result.key; Created = $result.created; Parent = $featureKeys[$story.FeatureId] })
}

$timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
$lines = @(
    '# Jira Creation Report',
    '',
    "Generated: $timestamp",
    "ProbeOnly: $ProbeOnly",
    '',
    '| Level | ID | Jira Key | Parent | Created In This Run |',
    '|---|---|---|---|---|'
)

foreach ($item in $created) {
    $lines += "| $($item.Level) | $($item.Id) | $($item.Key) | $($item.Parent) | $($item.Created) |"
}

Set-Content -Path $reportFile -Value $lines

$created | ConvertTo-Json -Depth 5
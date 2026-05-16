{{- /*
CIVIC-AI Platform Helper Templates
SPDX-License-Identifier: MIT
*/ -}}

{{- define "civic-platform.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "civic-platform.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{- define "civic-platform.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "civic-platform.labels" -}}
helm.sh/chart: {{ include "civic-platform.chart" . }}
{{ include "civic-platform.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/part-of: civic-ai
{{- end }}

{{- define "civic-platform.selectorLabels" -}}
app.kubernetes.io/name: {{ include "civic-platform.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{- define "civic-platform.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "civic-platform.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{- define "civic-platform.image" -}}
{{- $registry := .Values.global.imageRegistry | default .Values.image.repository -}}
{{- $name := .image.repository -}}
{{- $tag := .image.tag | default .Values.image.tag -}}
{{- printf "%s/%s:%s" $registry $name $tag -}}
{{- end }}

{{- define "civic-platform.probes" -}}
{{- with .probes }}
livenessProbe:
  httpGet:
    path: {{ .liveness.path }}
    port: {{ $.port }}
  initialDelaySeconds: {{ .liveness.initialDelaySeconds }}
  periodSeconds: {{ .liveness.periodSeconds }}
  timeoutSeconds: 5
  failureThreshold: 3
readinessProbe:
  httpGet:
    path: {{ .readiness.path }}
    port: {{ $.port }}
  initialDelaySeconds: {{ .readiness.initialDelaySeconds }}
  periodSeconds: {{ .readiness.periodSeconds }}
  timeoutSeconds: 3
{{- if .startup }}
startupProbe:
  httpGet:
    path: {{ .startup.path }}
    port: {{ $.port }}
  initialDelaySeconds: {{ .startup.initialDelaySeconds }}
  periodSeconds: {{ .startup.periodSeconds }}
  failureThreshold: {{ .startup.failureThreshold }}
{{- end }}
{{- end }}
{{- end }}

{{- define "civic-platform.envFrom" -}}
envFrom:
  - configMapRef:
      name: {{ .Values.configMapName | default (printf "%s-config" (include "civic-platform.fullname" .)) }}
{{- if .Values.secrets.enabled }}
  - secretRef:
      name: {{ .Values.secrets.name | default (printf "%s-secrets" (include "civic-platform.fullname" .)) }}
      optional: true
{{- end }}
{{- end }}

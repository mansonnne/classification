import { BookOpen, BrainCircuit, Database, Save, Trash2, UserRoundCog } from "lucide-react";
import axios from "axios";
import { useEffect, useMemo, useState } from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import {
  checkKnowledgeIntegrity,
  classifyInstance,
  createFeature,
  createPossibleValue,
  createProbabilityClass,
  deleteFeature,
  deletePossibleValue,
  deleteProbabilityClass,
  getKnowledgeBase,
  setClassFeatureDescription,
  setClassFeatureValues
} from "./api";
import type { ClassificationResult, Feature, KnowledgeBase, KnowledgeIntegrity, PossibleValue } from "./types";

const featureOrder = ["количество касаний", "скорость ответа", "уровень бюджета", "статус ЛПР", "количество возражений"];
type ExpertModuleId = "classes" | "features" | "possible-values" | "class-description" | "class-values" | "integrity";

const expertModules: Array<{ id: ExpertModuleId; title: string; description: string }> = [
  { id: "classes", title: "Классы вероятности", description: "Создание и удаление классов" },
  { id: "features", title: "Признаки", description: "Список и типы признаков" },
  { id: "possible-values", title: "Возможные значения", description: "Области значений признаков" },
  { id: "class-description", title: "Описание признаков класса", description: "Состав признаков для класса" },
  { id: "class-values", title: "Значение для класса", description: "Допустимые значения класса" },
  { id: "integrity", title: "Проверка полноты знаний", description: "Контроль базы знаний" }
];

function getEditorErrorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) {
    return formatEditorError("Операция редактора знаний не выполнена.");
  }

  const detail = error.response?.data?.detail;
  if (typeof detail === "string") {
    return formatEditorError(detail);
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const message = detail[0]?.msg;
    if (typeof message === "string") {
      return formatEditorError(message);
    }
  }
  return formatEditorError("Операция редактора знаний не выполнена. Проверьте корректность введённых значений.");
}

function formatEditorError(message: string): string {
  return `Ошибка: «${message}»`;
}

export function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <BrainCircuit aria-hidden="true" />
          <span>Классификация лидов</span>
        </div>
        <nav>
          <NavLink to="/" end>
            <UserRoundCog aria-hidden="true" />
            <span>Режим специалиста</span>
          </NavLink>
          <NavLink to="/expert">
            <Database aria-hidden="true" />
            <span>Режим эксперта</span>
          </NavLink>
        </nav>
      </aside>
      <main>
        <Routes>
          <Route path="/" element={<SpecialistMode />} />
          <Route path="/expert" element={<ExpertMode />} />
        </Routes>
      </main>
    </div>
  );
}

function SpecialistMode() {
  const [knowledgeBase, setKnowledgeBase] = useState<KnowledgeBase | null>(null);
  const [values, setValues] = useState<Record<string, string>>({
    "количество касаний": "5",
    "скорость ответа": "45",
    "уровень бюджета": "высокий",
    "статус ЛПР": "да",
    "количество возражений": "1"
  });
  const [result, setResult] = useState<ClassificationResult | null>(null);
  const [showKnowledgeBase, setShowKnowledgeBase] = useState(false);
  const [inputError, setInputError] = useState("");

  useEffect(() => {
    getKnowledgeBase().then(setKnowledgeBase);
  }, []);

  const features = useMemo(() => {
    const list = knowledgeBase?.признаки ?? [];
    return [...list].sort((a, b) => featureOrder.indexOf(a.название) - featureOrder.indexOf(b.название));
  }, [knowledgeBase]);

  async function submit() {
    const значение_для_экземпляра: Record<string, string | number> = {};
    for (const feature of features) {
      const rawValue = values[feature.название] ?? "";
      if (rawValue.toString().trim() === "") {
        setInputError(`Для признака «${feature.название}» необходимо задать значение для экземпляра.`);
        return;
      }
      значение_для_экземпляра[feature.название] =
        feature.тип_признака === "целочисленный" ? Number(rawValue) : rawValue.trim();
    }
    setInputError("");
    const response = await classifyInstance({
      описание_признаков_экземпляра: features.map((feature) => feature.название),
      значение_для_экземпляра
    });
    setResult(response);
  }

  return (
    <section className="workspace">
      <header className="page-header">
        <div>
          <p>Система ввода исходных данных</p>
          <h1>Ввод исходных данных</h1>
        </div>
        <button className="secondary-button" type="button" onClick={() => setShowKnowledgeBase((value) => !value)}>
          <BookOpen aria-hidden="true" />
          {showKnowledgeBase ? "Вернуться к вводу исходных данных" : "Посмотреть базу знаний"}
        </button>
      </header>

      {!showKnowledgeBase && (
        <div className="two-column">
          <div className="panel">
            <h2>Значение для экземпляра</h2>
            <div className="field-grid">
              {features.map((feature) => (
                <FeatureInput
                  key={feature.идентификатор}
                  feature={feature}
                  value={values[feature.название] ?? ""}
                  onChange={(value) => setValues((current) => ({ ...current, [feature.название]: value }))}
                />
              ))}
            </div>
            {inputError && <p className="error">{inputError}</p>}
            <button className="primary-button classify-button" type="button" onClick={submit}>
              Определить класс вероятности
            </button>
          </div>
          <ResultPanel result={result} />
        </div>
      )}

      {showKnowledgeBase && knowledgeBase && <KnowledgeBaseView knowledgeBase={knowledgeBase} />}
    </section>
  );
}

function ExpertMode() {
  const [knowledgeBase, setKnowledgeBase] = useState<KnowledgeBase | null>(null);
  const [integrity, setIntegrity] = useState<KnowledgeIntegrity | null>(null);
  const [newClassName, setNewClassName] = useState("");
  const [newFeatureName, setNewFeatureName] = useState("");
  const [newFeatureType, setNewFeatureType] = useState<"целочисленный" | "перечислимый">("целочисленный");
  const [selectedClass, setSelectedClass] = useState("");
  const [selectedFeature, setSelectedFeature] = useState("");
  const [newEnumValue, setNewEnumValue] = useState("");
  const [newMinNumeric, setNewMinNumeric] = useState("");
  const [newMaxNumeric, setNewMaxNumeric] = useState("");
  const [message, setMessage] = useState("");
  const [editorError, setEditorError] = useState("");
  const [activeModule, setActiveModule] = useState<ExpertModuleId>("classes");

  useEffect(() => {
    reloadKnowledgeBase();
  }, []);

  async function reloadKnowledgeBase() {
    const [base, check] = await Promise.all([getKnowledgeBase(), checkKnowledgeIntegrity()]);
    setKnowledgeBase(base);
    setIntegrity(check);
    setSelectedClass((current) => current || base.классы_вероятности[0]?.название || "");
    setSelectedFeature((current) => current || base.признаки[0]?.название || "");
  }

  async function runAction(action: () => Promise<void>, successMessage: string) {
    try {
      setEditorError("");
      await action();
      await reloadKnowledgeBase();
      setEditorError("");
      setMessage(successMessage);
    } catch (error) {
      setMessage("");
      setEditorError(getEditorErrorMessage(error));
    }
  }

  const selectedFeatureObject = knowledgeBase?.признаки.find((feature) => feature.название === selectedFeature);
  const selectedDescription =
    knowledgeBase?.описание_признаков_класса.find((item) => item.класс_вероятности === selectedClass)?.признаки ?? [];

  return (
    <section className="workspace">
      <header className="page-header">
        <div>
          <p>Редактор знаний и база знаний</p>
          <h1>Режим эксперта</h1>
        </div>
      </header>
      <div className="expert-module-nav" aria-label="Модули редактора знаний">
        {expertModules.map((module) => (
          <button
            className={activeModule === module.id ? "active" : ""}
            key={module.id}
            type="button"
            onClick={() => {
              setActiveModule(module.id);
              setMessage("");
              setEditorError("");
            }}
          >
            <span>{module.title}</span>
            <small>{module.description}</small>
          </button>
        ))}
      </div>
      {knowledgeBase && (
        <div className="expert-module-content">
          {message && <div className="panel notice wide">{message}</div>}
          {editorError && <div className="panel error-box wide">{editorError}</div>}
          {activeModule === "classes" && <div className="panel">
            <form
              className="inline-form"
              noValidate
              onSubmit={(event) => {
                event.preventDefault();
                if (!newClassName.trim()) {
                  setMessage("");
                  setEditorError(formatEditorError("Название класса вероятности не может быть пустым."));
                  return;
                }
                runAction(async () => {
                  await createProbabilityClass({ название: newClassName.trim() });
                  setNewClassName("");
                }, "Класс вероятности добавлен.");
              }}
            >
              <input value={newClassName} onChange={(event) => setNewClassName(event.target.value)} placeholder="Название" />
              <button className="primary-button compact" type="submit">
                Добавить
              </button>
            </form>
            {knowledgeBase.классы_вероятности.map((item) => (
              <div className="editable-row" key={item.идентификатор}>
                <span>{item.название}</span>
                <button
                  className="icon-button danger"
                  title="Удалить"
                  type="button"
                  onClick={() => runAction(() => deleteProbabilityClass(item.идентификатор), "Класс вероятности удалён.")}
                >
                  <Trash2 aria-hidden="true" />
                </button>
              </div>
            ))}
          </div>}
          {activeModule === "features" && <div className="panel">
            <form
              className="stacked-form"
              noValidate
              onSubmit={(event) => {
                event.preventDefault();
                if (!newFeatureName.trim()) {
                  setMessage("");
                  setEditorError(formatEditorError("Название признака не может быть пустым."));
                  return;
                }
                runAction(async () => {
                  await createFeature({ название: newFeatureName.trim(), тип_признака: newFeatureType });
                  setNewFeatureName("");
                }, "Признак добавлен.");
              }}
            >
              <input value={newFeatureName} onChange={(event) => setNewFeatureName(event.target.value)} placeholder="Название" />
              <select value={newFeatureType} onChange={(event) => setNewFeatureType(event.target.value as "целочисленный" | "перечислимый")}>
                <option value="целочисленный">целочисленный</option>
                <option value="перечислимый">перечислимый</option>
              </select>
              <button className="primary-button compact" type="submit">
                Добавить
              </button>
            </form>
            {knowledgeBase.признаки.map((item) => (
              <div className="editable-row" key={item.идентификатор}>
                <span>{item.название} ({item.тип_признака})</span>
                <button
                  className="icon-button danger"
                  title="Удалить"
                  type="button"
                  onClick={() => runAction(() => deleteFeature(item.идентификатор), "Признак удалён.")}
                >
                  <Trash2 aria-hidden="true" />
                </button>
              </div>
            ))}
          </div>}
          {activeModule === "possible-values" && <div className="panel">
            <div className="editor-controls">
              <select value={selectedFeature} onChange={(event) => setSelectedFeature(event.target.value)}>
                {knowledgeBase.признаки.map((feature) => (
                  <option key={feature.идентификатор} value={feature.название}>{feature.название}</option>
                ))}
              </select>
              {selectedFeatureObject?.тип_признака === "целочисленный" ? (
                <>
                  <input required value={newMinNumeric} onChange={(event) => setNewMinNumeric(event.target.value)} placeholder="минимум_числовой" type="number" />
                  <input required value={newMaxNumeric} onChange={(event) => setNewMaxNumeric(event.target.value)} placeholder="максимум_числовой" type="number" />
                </>
              ) : (
                <input required value={newEnumValue} onChange={(event) => setNewEnumValue(event.target.value)} placeholder="перечислимое_значение" />
              )}
              <button
                className="primary-button compact"
                type="button"
                onClick={() => {
                  if (selectedFeatureObject?.тип_признака === "целочисленный") {
                    if (newMinNumeric.trim() === "" || newMaxNumeric.trim() === "") {
                      setMessage("");
                      setEditorError(formatEditorError("Для целочисленного признака необходимо задать минимум_числовой и максимум_числовой."));
                      return;
                    }
                    if (Number(newMinNumeric) > Number(newMaxNumeric)) {
                      setMessage("");
                      setEditorError(formatEditorError("Минимум числовой не может быть больше максимума числового."));
                      return;
                    }
                  }
                  if (selectedFeatureObject?.тип_признака === "перечислимый" && !newEnumValue.trim()) {
                    setMessage("");
                    setEditorError(formatEditorError("Перечислимое значение не может быть пустым."));
                    return;
                  }
                  runAction(async () => {
                    await createPossibleValue({
                      признак: selectedFeature,
                      минимум_числовой: selectedFeatureObject?.тип_признака === "целочисленный" ? Number(newMinNumeric) : null,
                      максимум_числовой: selectedFeatureObject?.тип_признака === "целочисленный" ? Number(newMaxNumeric) : null,
                      перечислимое_значение: selectedFeatureObject?.тип_признака === "перечислимый" ? newEnumValue.trim() : null
                    });
                    setNewMinNumeric("");
                    setNewMaxNumeric("");
                    setNewEnumValue("");
                  }, "Возможное значение добавлено.");
                }}
              >
                Добавить
              </button>
            </div>
            <div className="editable-list">
              {selectedFeatureObject?.возможные_значения.map((value) => (
                <div className="editable-row" key={value.идентификатор}>
                  <span>{formatValue(value)}</span>
                  <button
                    className="icon-button danger"
                    title="Удалить"
                    type="button"
                    onClick={() => {
                      if (value.идентификатор !== null) {
                        runAction(() => deletePossibleValue(value.идентификатор!), "Возможное значение удалено.");
                      }
                    }}
                  >
                    <Trash2 aria-hidden="true" />
                  </button>
                </div>
              ))}
            </div>
          </div>}
          {activeModule === "class-description" && <div className="panel">
            <div className="editor-controls">
              <select value={selectedClass} onChange={(event) => setSelectedClass(event.target.value)}>
                {knowledgeBase.классы_вероятности.map((item) => (
                  <option key={item.идентификатор} value={item.название}>{item.название}</option>
                ))}
              </select>
              <button
                className="primary-button compact"
                type="button"
                disabled={selectedDescription.length === 0}
                onClick={() => runAction(() => setClassFeatureDescription({
                  класс_вероятности: selectedClass,
                  признаки: selectedDescription
                }), "Описание признаков класса сохранено.")}
              >
                Сохранить
              </button>
            </div>
            <div className="checkbox-grid">
              {knowledgeBase.признаки.map((feature) => (
                <label key={feature.идентификатор}>
                  <input
                    type="checkbox"
                    checked={selectedDescription.includes(feature.название)}
                    onChange={(event) => {
                      const next = event.target.checked
                        ? [...selectedDescription, feature.название]
                        : selectedDescription.filter((name) => name !== feature.название);
                      setKnowledgeBase({
                        ...knowledgeBase,
                        описание_признаков_класса: [
                          ...knowledgeBase.описание_признаков_класса.filter((item) => item.класс_вероятности !== selectedClass),
                          { класс_вероятности: selectedClass, признаки: next }
                        ]
                      });
                    }}
                  />
                  {feature.название}
                </label>
              ))}
            </div>
          </div>}
          {activeModule === "class-values" && <div className="panel">
            <ClassFeatureValueEditor
              knowledgeBase={knowledgeBase}
              selectedClass={selectedClass}
              onClassChange={setSelectedClass}
              onSave={(признак, значения) => runAction(() => setClassFeatureValues({
                класс_вероятности: selectedClass,
                признак,
                значения
              }), "Значение для класса сохранено.")}
            />
          </div>}
          {activeModule === "integrity" && <div className="panel">
            {integrity?.база_знаний_полна ? (
              <p className="success">База знаний заполнена полностью и не содержит противоречий.</p>
            ) : (
              integrity?.ошибки.map((error) => <p className="error" key={error}>{error}</p>)
            )}
          </div>}
        </div>
      )}
    </section>
  );
}

function ClassFeatureValueEditor(props: {
  knowledgeBase: KnowledgeBase;
  selectedClass: string;
  onClassChange: (className: string) => void;
  onSave: (признак: string, значения: PossibleValue[]) => Promise<void>;
}) {
  const [selectedFeatureName, setSelectedFeatureName] = useState("");
  const classDescription =
    props.knowledgeBase.описание_признаков_класса.find((item) => item.класс_вероятности === props.selectedClass)?.признаки ?? [];
  const features = props.knowledgeBase.признаки.filter((feature) => classDescription.includes(feature.название));
  const selectedFeature = features.find((feature) => feature.название === selectedFeatureName) ?? features[0];
  const currentValues =
    selectedFeature
      ? props.knowledgeBase.значение_для_класса.find(
          (item) => item.класс_вероятности === props.selectedClass && item.признак === selectedFeature.название
        )?.значения ?? []
      : [];
  const currentValuesKey = currentValues.map(formatValue).join("|");
  const [selectedValues, setSelectedValues] = useState<string[]>(currentValues.map(formatValue));

  useEffect(() => {
    setSelectedFeatureName(features[0]?.название ?? "");
  }, [props.selectedClass, classDescription.join("|")]);

  useEffect(() => {
    setSelectedValues(currentValues.map(formatValue));
  }, [props.selectedClass, selectedFeature?.название, currentValuesKey]);

  async function save() {
    if (!selectedFeature) {
      return;
    }
    await props.onSave(
      selectedFeature.название,
      selectedFeature.возможные_значения.filter((value) => selectedValues.includes(formatValue(value))),
    );
  }

  if (features.length === 0) {
    return (
      <div className="class-value-browser">
        <ClassValueClassList
          classes={props.knowledgeBase.классы_вероятности}
          selectedClass={props.selectedClass}
          onClassChange={props.onClassChange}
        />
        <div className="class-value-pane muted-pane">Для выбранного класса вероятности не сформировано описание признаков класса.</div>
        <div className="class-value-pane" />
      </div>
    );
  }

  return (
    <div className="class-value-browser">
      <ClassValueClassList
        classes={props.knowledgeBase.классы_вероятности}
        selectedClass={props.selectedClass}
        onClassChange={props.onClassChange}
      />
      <div className="class-value-pane">
        {features.map((feature) => (
          <button
            className={feature.название === selectedFeature?.название ? "class-value-nav-item active" : "class-value-nav-item"}
            key={feature.идентификатор}
            type="button"
            onClick={() => setSelectedFeatureName(feature.название)}
          >
            {capitalizeFeature(feature.название)}
          </button>
        ))}
      </div>
      <div className="class-value-pane value-selection-pane">
        <div className="checkbox-grid value-choice-list">
          {selectedFeature?.возможные_значения.map((value) => {
            const formattedValue = formatValue(value);
            const isSingleChoice = selectedFeature.тип_признака === "целочисленный";
            return (
              <label key={value.идентификатор ?? formattedValue}>
                <input
                  checked={selectedValues.includes(formattedValue)}
                  type="checkbox"
                  onChange={(event) => {
                    if (isSingleChoice) {
                      setSelectedValues(event.target.checked ? [formattedValue] : []);
                      return;
                    }
                    setSelectedValues((current) => (
                      event.target.checked
                        ? [...current, formattedValue]
                        : current.filter((item) => item !== formattedValue)
                    ));
                  }}
                />
                {formattedValue}
              </label>
            );
          })}
        </div>
        <button className="primary-button compact save-in-pane" type="button" onClick={save}>
          Сохранить
        </button>
      </div>
    </div>
  );
}

function ClassValueClassList(props: {
  classes: KnowledgeBase["классы_вероятности"];
  selectedClass: string;
  onClassChange: (className: string) => void;
}) {
  return (
    <div className="class-value-pane">
      {props.classes.map((item) => (
        <button
          className={item.название === props.selectedClass ? "class-value-nav-item active" : "class-value-nav-item"}
          key={item.идентификатор}
          type="button"
          onClick={() => props.onClassChange(item.название)}
        >
          {item.название}
        </button>
      ))}
    </div>
  );
}

function FeatureInput(props: { feature: Feature; value: string; onChange: (value: string) => void }) {
  const { feature, value, onChange } = props;
  const interval = feature.возможные_значения.find((item) => item.минимум_числовой !== null);
  const enumValues = feature.возможные_значения.filter((item) => item.перечислимое_значение !== null);

  return (
    <label className="input-block">
      <span>{feature.название}</span>
      {feature.тип_признака === "целочисленный" ? (
        <input
          type="number"
          required
          value={value}
          min={interval?.минимум_числовой ?? undefined}
          max={interval?.максимум_числовой ?? undefined}
          onChange={(event) => onChange(event.target.value)}
        />
      ) : (
        <select required value={value} onChange={(event) => onChange(event.target.value)}>
          {enumValues.map((item) => (
            <option key={item.идентификатор ?? item.перечислимое_значение} value={item.перечислимое_значение ?? ""}>
              {item.перечислимое_значение}
            </option>
          ))}
        </select>
      )}
    </label>
  );
}

function ResultPanel({ result }: { result: ClassificationResult | null }) {
  const explanation = result?.экземпляр_лида
    ? result.объяснение
    : result?.объяснение.filter((line) => line !== "Класс вероятности покупки не определён.") ?? [];

  return (
    <div className="panel result-panel">
      <h2>Результат классификации</h2>
      {!result && <p>Результат будет выведен после запуска процедуры классификации.</p>}
      {result && (
        <>
          <div className={result.экземпляр_лида ? "result success" : "result error"}>
            {result.экземпляр_лида ? `Класс вероятности покупки: ${result.экземпляр_лида}` : "Класс вероятности покупки не определён."}
          </div>
          {result.вероятность !== null && <p>Вероятность принадлежности: {result.вероятность.toFixed(3)}</p>}
          {explanation.map((line) => <p key={line}>{line}</p>)}
          {result.опровергнутые_классы.map((item) => <p key={`${item.класс_вероятности}-${item.признак}`}>{item.сообщение}</p>)}
          {result.ранжированный_список_классов_кандидатов.length > 0 && (
            <div>
              <h3>Ранжированный список классов-кандидатов</h3>
              {result.ранжированный_список_классов_кандидатов.map((item) => (
                <p key={item.класс_вероятности}>{item.класс_вероятности}: {item.вероятность.toFixed(3)}</p>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}

function KnowledgeBaseView({ knowledgeBase }: { knowledgeBase: KnowledgeBase }) {
  const [selectedClass, setSelectedClass] = useState(knowledgeBase.классы_вероятности[0]?.название ?? "");
  const selectedClassIndex = Math.max(
    0,
    knowledgeBase.классы_вероятности.findIndex((item) => item.название === selectedClass),
  );
  const description =
    knowledgeBase.описание_признаков_класса.find((item) => item.класс_вероятности === selectedClass)?.признаки ?? [];
  const classValues = knowledgeBase.значение_для_класса.filter((item) => item.класс_вероятности === selectedClass);
  const rows = description.map((featureName) => ({
    признак: featureName,
    значения: classValues.find((item) => item.признак === featureName)?.значения ?? []
  }));

  return (
    <div className="knowledge-section">
      <div className="knowledge-content">
        <h2>Просмотр базы знаний</h2>
        <div
          className="segmented-control"
          role="tablist"
          aria-label="Классы вероятности"
          style={{ "--selected-index": selectedClassIndex } as React.CSSProperties}
        >
          {knowledgeBase.классы_вероятности.map((item) => (
            <button
              className={item.название === selectedClass ? "active" : ""}
              key={item.идентификатор}
              type="button"
              onClick={() => setSelectedClass(item.название)}
            >
              {item.название}
            </button>
          ))}
        </div>

        <h3>Признаки класса «{selectedClass}»</h3>
        <div className="class-values-table">
          {rows.map((row) => (
            <div className="class-values-row" key={row.признак}>
              <span>{capitalizeFeature(row.признак)}</span>
              <strong className={row.значения.length > 0 ? "" : "missing-value"}>
                {row.значения.length > 0 ? row.значения.map(formatValue).join(", ") : "не задано"}
              </strong>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function ValueList({ knowledgeBase }: { knowledgeBase: KnowledgeBase }) {
  return (
    <div className="knowledge-list">
      {knowledgeBase.признаки.map((feature) => (
        <p key={feature.идентификатор}>
          <strong>{feature.название}</strong>: {feature.возможные_значения.map(formatValue).join(", ")}
        </p>
      ))}
    </div>
  );
}

function TermPanel({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="panel">
      <h2>{title}</h2>
      {items.map((item) => <p key={item}>{item}</p>)}
    </div>
  );
}

function formatValue(value: PossibleValue): string {
  if (value.перечислимое_значение !== null) {
    return value.перечислимое_значение;
  }
  return `[${value.минимум_числовой}; ${value.максимум_числовой}]`;
}

function capitalizeFeature(value: string): string {
  return value.length > 0 ? value[0].toUpperCase() + value.slice(1) : value;
}

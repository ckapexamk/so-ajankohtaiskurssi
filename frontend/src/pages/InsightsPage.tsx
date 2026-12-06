import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import apiReq from "../api/client";

import EmptyState from "../components/EmptyState";
import {
  Alert,
  Button,
  Container,
  Divider,
  Group,
  Loader,
  DataList,
  List,
  Paper,
  SegmentedControl,
  Stack,
  Title,
  TextInput,
} from "@mantine/core";

interface Insight {
  summary: string;
  strengths: string[];
  recommendations: string[];
  caveats: string[];
}

interface InsightRequest {
  period: Period;
  focus?: string;
}

type Period = "week" | "month";

const InsightsPage: React.FC = (): React.ReactElement => {
  const [period, setPeriod] = useState<Period>("week");
  const [focus, setFocus] = useState<string>("");

  const insights = useMutation<Insight, Error, InsightRequest>({
    mutationFn: (data) =>
      apiReq<Insight>("/ai/insights", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  });

  function handleSubmit(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault();

    const useFocus = focus.trim();
    insights.mutate({
      period,
      ...(useFocus ? { focus: useFocus } : {}),
    });
  }

  if (insights.isPending) {
    return (
      <EmptyState
        title="Generating insight..."
        action={<Loader color="blue" type="bars" />}
      />
    );
  }

  if (insights.isError) {
    return (
      <Alert color="red" variant="filled">
        {insights.error instanceof Error
          ? insights.error.message
          : "Could not load insights."}
      </Alert>
    );
  }

  return (
    <>
      <Container fluid style={{ maxWidth: 800, margin: "0 auto" }}>
        <Title>AI-Insights</Title>

        <Paper p="md" m="md">
          <Stack>
            <form
              onSubmit={handleSubmit}
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "0.5em",
              }}
            >
              <SegmentedControl
                aria-label="Period selection"
                value={period}
                onChange={(value) => {
                  if (value === "month" || value === "week") setPeriod(value);
                }}
                data={[
                  { label: "Month", value: "month" },
                  { label: "Week", value: "week" },
                ]}
              />

              <TextInput
                label="Focus (optional)"
                value={focus}
                onChange={(event) => setFocus(event.currentTarget.value)}
              />
              <Group mb="xl" mt="md">
                <Button
                  type="submit"
                  loading={insights.isPending}
                  variant="gradient"
                  gradient={{
                    from: "blue",
                    to: "cyan",
                    deg: 90,
                  }}
                >
                  Generate insight
                </Button>
              </Group>
            </form>
          </Stack>
          {insights.data && (
            <Stack>
              <Title order={2}>Generated Insight</Title>
            <Paper p="xl" shadow="sm">
              <DataList orientation="vertical">
                <DataList.Item mb="md">
                  <DataList.ItemLabel fz="xl">Summary</DataList.ItemLabel>
                  <DataList.ItemValue>
                    {insights.data?.summary ? insights.data.summary  : "No summary returned."}
                  </DataList.ItemValue>
                </DataList.Item>
                <DataList.Item>
                  <DataList.ItemLabel>Strengths</DataList.ItemLabel>
                  <DataList.ItemValue>
                    <List withPadding>
                      {insights.data.strengths.map((strength, index) => (
                        <List.Item fz="sm" key={`${strength}-${index}`}>{strength}</List.Item>
                      ))}
                    </List>
                  </DataList.ItemValue>
                </DataList.Item>
                <DataList.Item>
                  <DataList.ItemLabel>Recommendations</DataList.ItemLabel>
                  <DataList.ItemValue>
                    <List withPadding>
                      {insights.data.recommendations.map((recommendation, index) => (
                        <List.Item fz="sm" key={`${recommendation}-${index}`}>{recommendation}</List.Item>
                      ))}
                    </List>
                  </DataList.ItemValue>
                </DataList.Item>
                <DataList.Item>
                  <DataList.ItemLabel>Caveats</DataList.ItemLabel>
                  <DataList.ItemValue>
                    <List withPadding>
                      {insights.data.caveats.map((caveat, index) => (
                        <List.Item fz="sm" key={`${caveat}-${index}`}>{caveat}</List.Item>
                      ))}
                    </List>
                  </DataList.ItemValue>
                </DataList.Item>
              </DataList>
            </Paper>
          </Stack>
          )}
        </Paper>
      </Container>
    </>
  );
};

export default InsightsPage;
